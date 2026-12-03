"""Export a geographically bounded PostGIS category population to CSV.

Run: python -m TileWorks.extract_features --config config/omt_peaks.yml \
     --bbox '-126,24.5,-102,50' --database 'host=localhost dbname=gis' \
     --output build/peaks_base_features.csv

Requires PyYAML and psycopg 3 (pip install 'psycopg[binary]' PyYAML).
View owns eligibility; profile owns exported columns; normalization is pure.
"""
from __future__ import annotations

import argparse
import csv
import logging
from collections import Counter
from pathlib import Path
import re
import math
import os
import tempfile

import yaml

from GeoVectorTools.feature_normalization import normalize_field
from GeoVectorTools.significant_tag_counter import SignificantTagCounter


LOGGER = logging.getLogger('extract_features')
_IDENTIFIER = re.compile(r'^[A-Za-z_][A-Za-z0-9_]*$')
_RELATION = re.compile(r'^([A-Za-z_][A-Za-z0-9_]*)\.([A-Za-z_][A-Za-z0-9_]*)$')
_CORE = ('osm_id', 'fault_id', 'name', 'class', 'subclass', 'short_name')
_FORBIDDEN = {'prominence', 'article_length', 'name_score', 'category_score', 'relief_p25', 'rank'}


class ExtractionError(ValueError):
    pass


def _ident(name):
    if not isinstance(name, str) or not _IDENTIFIER.fullmatch(name):
        raise ExtractionError(f'Invalid SQL identifier: {name!r}')
    return '"' + name + '"'


def _relation(name):
    match = _RELATION.fullmatch(name) if isinstance(name, str) else None
    if not match:
        raise ExtractionError(f'Expected schema-qualified view name, got {name!r}')
    return '.'.join(_ident(x) for x in match.groups())


def parse_bbox(text):
    try:
        parts = [float(x.strip()) for x in text.split(',')]
    except (AttributeError, ValueError) as exc:
        raise ExtractionError('BBOX must be west,south,east,north') from exc
    if len(parts) != 4 or not all(math.isfinite(v) for v in parts):
        raise ExtractionError('BBOX must contain four finite coordinates')
    w, s, e, n = parts
    if not (-180 <= w < e <= 180 and -90 <= s < n <= 90):
        raise ExtractionError('BBOX must be ordered WGS84 west,south,east,north (no antimeridian crossing)')
    return parts


def load_spec(path, profile='base_features', layer_name=None, include_tag_count=False):
    """Read a VectorLayers config; validate the extraction-specific contract."""
    with open(path, encoding='utf-8') as fp:
        config = yaml.safe_load(fp)
    if not isinstance(config, dict) or config.get('config_type') != 'VectorLayers':
        raise ExtractionError('Expected a VectorLayers YAML document')
    layers = config.get('layers')
    if not isinstance(layers, list):
        raise ExtractionError('Missing layers list')
    matches = [x for x in layers if isinstance(x, dict) and
               (layer_name is None or x.get('name') == layer_name)]
    if len(matches) != 1:
        raise ExtractionError('Specify --layer to select exactly one layer')
    layer = matches[0]
    relation = layer.get('view', {}).get('relation')
    _relation(relation)
    declared = {field['name'] for field in layer.get('fields', [])}
    profiles = layer.get('extraction', {}).get('profiles', {})
    entry = profiles.get(profile)
    if not isinstance(entry, dict):
        raise ExtractionError(f'Unknown extraction profile: {profile}')
    columns = entry.get('output_fields')
    tags = entry.get('tag_fields', [])
    if not isinstance(columns, list) or not isinstance(tags, list):
        raise ExtractionError('output_fields and tag_fields must be lists')
    if 'tags' in columns or 'original_way' in columns or 'map_way' in columns:
        raise ExtractionError('Raw tags/geometry must not be CSV output_fields; use tag_fields')
    for field in columns:
        if field not in declared:
            raise ExtractionError(f'Unknown view output field: {field}')
    if include_tag_count and 'tags' not in declared:
        raise ExtractionError('tag_count requires a tags field in the selected published view')
    if include_tag_count and not all('tag_store' in b for b in layer.get('sources', {}).get('branches', [])):
        raise ExtractionError('tag_count requires an OSM tag_store in each source branch')
    if include_tag_count and 'tag_count' in columns + tags:
        raise ExtractionError('tag_count is derived; remove it from output_fields/tag_fields')
    if tags and 'tags' not in declared:
        raise ExtractionError('tag_fields requires a tags column in the published view')
    if tags and not all('tag_store' in b for b in layer.get('sources', {}).get('branches', [])):
        raise ExtractionError('Some source branches lack an OSM tag_store')
    for tag in tags:
        if not isinstance(tag, str) or not tag.strip():
            raise ExtractionError('Each tag_fields entry must be a nonempty string')
    if len(set(columns + tags)) != len(columns + tags):
        raise ExtractionError('Duplicate or colliding CSV output field names')
    forbidden = (set(columns) | set(tags)) & _FORBIDDEN
    if forbidden:
        raise ExtractionError(f'Downstream-owned fields cannot be extracted: {sorted(forbidden)}')
    identity = 'fault_id' if 'fault_id' in declared else 'osm_id'
    if identity not in declared:
        raise ExtractionError('Expected fault_id or osm_id in view fields')
    if 'name' not in declared:
        raise ExtractionError('View must expose name')
    for name in columns:
        _ident(name)
    return relation, identity, columns, tags


def build_sql(relation, identity, columns, tags, include_tag_count=False):
    """Generate trusted identifier-quoted SQL; BBOX and tag keys are parameters."""
    fields = [identity, 'name', 'lat', 'lon']
    projections = [f'src.{_ident(identity)} AS "{identity}"', 'src."name" AS "name"',
                   'ST_Y(ST_Transform(ST_PointOnSurface(src."map_way"), 4326)) AS "lat"',
                   'ST_X(ST_Transform(ST_PointOnSurface(src."map_way"), 4326)) AS "lon"']
    for name in columns:
        if name in {identity, 'name'}:
            continue
        if name in {'lat', 'lon'}:
            raise ExtractionError('lat/lon are generated coordinates and cannot be view columns')
        fields.append(name)
        projections.append(f'src.{_ident(name)} AS {_ident(name)}')
    for index, tag in enumerate(tags):
        if tag in fields:
            raise ExtractionError(f'Collision with base CSV field: {tag}')
        fields.append(tag)
        # OSM keys (e.g. geyser:height) are data, not SQL identifiers. Use a
        # generated SQL alias while preserving the original key in the CSV header.
        # Values are associated with CSV columns positionally in export().
        projections.append(f'(src."tags" -> %s) AS "_extract_tag_{index}"')
    if include_tag_count:
        if 'tag_count' in fields:
            raise ExtractionError('tag_count collides with an existing CSV field')
        # PostgreSQL hstore akeys() returns text[]; avoids transporting tag values.
        projections.append('akeys(src."tags") AS "_tag_count_keys"')
    sql = ('SELECT ' + ', '.join(projections) + '\nFROM ' + _relation(relation) +
           ' AS src\nWHERE ST_Intersects(src."original_way", '
           'ST_Transform(ST_MakeEnvelope(%s, %s, %s, %s, 4326), '
           'ST_SRID(src."original_way")))\n'
           f'ORDER BY src.{_ident(identity)}')
    return sql, fields, tags


def export(connection, spec, bbox, destination, tag_counter=None):
    relation, identity, columns, tags = spec
    if tag_counter is not None and 'tag_count' in columns + tags:
        raise ExtractionError('tag_count is a derived field; remove it from output_fields/tag_fields')
    query, fieldnames, tag_params = build_sql(
        relation, identity, columns, tags, include_tag_count=tag_counter is not None)
    if tag_counter is not None:
        fieldnames.append('tag_count')
    params = tag_params + bbox
    dest = Path(destination)
    if not dest.parent.is_dir():
        raise ExtractionError(f'Output directory does not exist: {dest.parent}')
    counts = Counter()
    invalid = Counter()
    rows = 0
    # Stream without materializing millions of records in Python memory.
    fd, pending = tempfile.mkstemp(prefix=dest.name + '.', suffix='.tmp', dir=dest.parent)
    try:
        with connection.cursor(name='feature_extract') as cursor, os.fdopen(fd, 'w', newline='', encoding='utf-8') as fp:
            cursor.execute(query, params)
            writer = csv.DictWriter(fp, fieldnames=fieldnames)
            writer.writeheader()
            for values in cursor:
                if tag_counter is not None:
                    *data_values, tag_keys = values
                    record = dict(zip(fieldnames[:-1], data_values))
                    record['tag_count'] = tag_counter.count(tag_keys)
                else:
                    record = dict(zip(fieldnames, values))
                for field in tag_params:
                    record[field], bad = normalize_field(field, record[field])
                    invalid[field] += bool(bad)
                for field in fieldnames:
                    counts[field] += record[field] is not None
                writer.writerow({key: '' if val is None else val for key, val in record.items()})
                rows += 1
        os.replace(pending, dest)
    finally:
        if os.path.exists(pending):
            os.unlink(pending)
    LOGGER.info('Extracted %s rows to %s from %s', rows, dest, relation)
    LOGGER.info(f"Extract includes: {columns}")
    for key in fieldnames:
        LOGGER.debug('  %s: present=%s missing=%s invalid=%s', key, counts[key], rows-counts[key], invalid[key])
    if rows == 0:
        LOGGER.warning('Query returned zero features; wrote header-only CSV')
    for tag in tags:
        if rows and not counts[tag]:
            LOGGER.warning('Configured OSM tag %r never appeared; verify spelling and source data', tag)
    return rows


def add_cli_arguments(parser: argparse.ArgumentParser) -> None:
    """Register operation-specific command-line arguments."""
    parser.add_argument('--config', required=True)
    parser.add_argument('--layer', help='Layer name (only necessary for multi-layer YAML)')
    parser.add_argument('--profile', default='base_features')
    parser.add_argument('--bbox', required=True, help='west,south,east,north, WGS84')
    parser.add_argument('--database', required=True, help='libpq connection string')
    parser.add_argument('--output', required=True)
    parser.add_argument('--count-tags', action='store_true',
                        help='Generate tag_count from OSM tag keys using --tag-count-config')
    parser.add_argument('--tag-count-config', type=Path,
                        help='Rules YAML for --count-tags (ignored unless counting is enabled)')


def execute_cli(args: argparse.Namespace) -> int | None:
    """Execute the operation with parsed arguments and return its original status."""
    from GeoVectorTools.cli_commands.errors import exit_with_message as _cli_exit
    logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
    try:
        spec = load_spec(args.config, args.profile, args.layer,
                         include_tag_count=args.count_tags)
        bbox = parse_bbox(args.bbox)
        tag_counter = None
        if args.count_tags:
            if args.tag_count_config is None:
                raise ExtractionError('--count-tags requires --tag-count-config PATH')
            try:
                tag_counter = SignificantTagCounter(str(args.tag_count_config))
            except ValueError as exc:
                raise ExtractionError(str(exc)) from exc
        try:
            import psycopg
        except ImportError as exc:
            raise ExtractionError('Install psycopg 3: pip install "psycopg[binary]"') from exc
        with psycopg.connect(args.database) as connection:
            export(connection, spec, bbox, args.output, tag_counter=tag_counter)
    except (ExtractionError, OSError, yaml.YAMLError) as exc:
        _cli_exit(2, f'ERROR: {exc}\n')
    except Exception as exc:
        _cli_exit(1, f'Database/extraction failure: {exc}\n')
