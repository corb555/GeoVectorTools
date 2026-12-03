#!/usr/bin/env python3
"""Classify OSM GeoPackage polygons into ordered, named thematic layers.

Each source feature is inspected once. The first matching class owns it;
area rejection does not fall through to another class. Empty layers are valid.
Attributes are preserved; theme_value is added. Optional per-class Chaikin
smoothing rounds polygon boundaries after area filtering. Optional topology-preserving
simplification removes redundant vertices after smoothing. Invalid input or
output geometry is repaired using Shapely when possible; unsuccessful
generalization is reported and falls back without dropping features.
"""
from __future__ import annotations

import argparse

import json
import math
import re
import sys
import tempfile
from collections import Counter
from dataclasses import dataclass, replace
from pathlib import Path
from collections.abc import Mapping, Sequence

import fiona
import numpy as np
from pyproj import CRS, Transformer
from shapely.geometry import GeometryCollection, MultiPolygon, Polygon, mapping, shape
from shapely.ops import transform
from shapely.validation import explain_validity, make_valid
from shapely.errors import ShapelyError

from GeoVectorTools.osm_to_gpkg import ProgressReporter, OSM_OTHER_TAG_PATTERN
from geo_framework.classification import AttributeTest, MatchRule, load_theme_config
from geo_framework.yaml_util.yaml_reader import ConfigError

VALUE_FIELD = 'theme_value'
BATCH_SIZE = 1000
EQUAL_AREA_CRS = 'EPSG:6933'
MAX_CHAIKIN_ITERATIONS = 4
DEFAULT_CHAIKIN_RATIO = 0.25
MIN_RING_VERTICES = 3



def osm_tags(properties: Mapping) -> dict[str, str]:
    """Read GDAL HSTORE other_tags plus dedicated OSM fields."""
    def unescape(value: str) -> str:
        return re.sub(r'\\(.)', r'\1', value)
    raw = properties.get('other_tags') or ''
    tags = {unescape(k): unescape(v) for k, v in OSM_OTHER_TAG_PATTERN.findall(raw)}
    tags.update({k: str(v) for k, v in properties.items() if v is not None and k != 'other_tags'})
    return tags

@dataclass(frozen=True, slots=True)
class Rule:
    """Compiled class with independent tag and area predicates."""
    name: str
    value: int
    predicate: MatchRule
    min_area_m2: float
    exemptions: tuple[AttributeTest, ...]
    chaikin_iterations: int = 0
    simplify_tolerance_m: float = 0.0
    chaikin_ratio: float = DEFAULT_CHAIKIN_RATIO

    @classmethod
    def from_mapping(cls, entry: Mapping) -> Rule:
        """Compile a validated category using the shared expression language."""
        return cls(entry['name'], entry['value'], MatchRule.from_mapping(entry),
                   entry.get('min_area_m2', 0),
                   tuple(AttributeTest.parse(x) for x in entry.get('area_exempt_tags', ())),
                   entry.get('chaikin_iterations', 0),
                   entry.get('simplify_tolerance_m', 0.0),
                   entry.get('chaikin_ratio', DEFAULT_CHAIKIN_RATIO))

    def matches(self, tags: Mapping[str, str]) -> bool:
        """Evaluate the shared include, require and exclude predicates."""
        return self.predicate.matches(tags)


def _chaikin_ring(coords: np.ndarray, iterations: int, ratio: float = DEFAULT_CHAIKIN_RATIO) -> np.ndarray:
    """Round a closed ring using vectorized cyclic corner cutting.

    Args:
        coords: Closed ring coordinates, including the repeated closing vertex.
        iterations: Number of corner-cutting passes.
        ratio: Fraction of each edge cut at its endpoints.

    Returns:
        Closed smoothed ring, retaining all coordinate dimensions.
    """
    pts = np.asarray(coords[:-1], dtype=np.float64)
    pts = pts[np.any(pts != np.roll(pts, -1, axis=0), axis=1)]
    if len(pts) < MIN_RING_VERTICES or not np.all(np.isfinite(pts)):
        raise ValueError('Degenerate or nonfinite polygon ring')
    for _ in range(iterations):
        nxt = np.roll(pts, -1, axis=0)
        out = np.empty((len(pts) * 2, pts.shape[1]), dtype=np.float64)
        out[0::2] = (1.0 - ratio) * pts + ratio * nxt
        out[1::2] = ratio * pts + (1.0 - ratio) * nxt
        pts = out
    return np.vstack((pts, pts[:1]))


def _polygon_parts(geom) -> list[Polygon]:
    """Collect polygonal parts of a Shapely repair without dropping polygon area."""
    if isinstance(geom, Polygon):
        return [geom] if not geom.is_empty and geom.area > 0 else []
    if isinstance(geom, (MultiPolygon, GeometryCollection)):
        return [part for member in geom.geoms for part in _polygon_parts(member)]
    return []


def _coerce_polygonal(geom, target_type: str):
    """Return valid polygonal geometry compatible with the destination schema."""
    parts = _polygon_parts(geom)
    if not parts or (target_type == 'Polygon' and len(parts) != 1):
        raise ValueError('No compatible polygonal geometry after repair')
    result = parts[0] if target_type == 'Polygon' else MultiPolygon(parts)
    if result.is_empty or not result.is_valid or not math.isfinite(result.area) or result.area <= 0:
        raise ValueError(f'Invalid polygonal result: {explain_validity(result)}')
    return result


def _chaikin_geom(geom, iterations: int, ratio: float = DEFAULT_CHAIKIN_RATIO):
    """Smooth exterior and interior rings without changing polygon membership."""
    def smooth_one(poly: Polygon) -> Polygon:
        return Polygon(_chaikin_ring(np.asarray(poly.exterior.coords), iterations, ratio),
                       [_chaikin_ring(np.asarray(r.coords), iterations, ratio) for r in poly.interiors])

    return (smooth_one(geom) if isinstance(geom, Polygon) else
            MultiPolygon([smooth_one(p) for p in geom.geoms]))


def safe_chaikin_smooth(geom, *, iterations: int, target_geom_type: str,
                        simplify_tolerance: float = 0.0,
                        ratio: float = DEFAULT_CHAIKIN_RATIO):
    """Generalize a polygon with Shapely repair and schema-safe fallback.

    Args:
        geom: Original polygon or multipolygon.
        iterations: Corner-cutting passes, zero disables smoothing.
        target_geom_type: Fiona output layer geometry type.
        simplify_tolerance: Nonnegative simplification distance in CRS units.
        ratio: Corner-cutting fraction, strictly between zero and 0.5.

    Returns:
        Tuple of geometry, status, and explanatory warning text (if applicable).
        Status is unchanged, ok, repaired or fallback. A fallback retains the
        last valid compatible pre-smoothing geometry, or the original feature.

    Raises:
        ValueError: If the generalization options are invalid.
    """
    if isinstance(iterations, bool) or not isinstance(iterations, int) or not 0 <= iterations <= MAX_CHAIKIN_ITERATIONS:
        raise ValueError(f'Chaikin iterations must be in [0, {MAX_CHAIKIN_ITERATIONS}]')
    if isinstance(ratio, bool) or not math.isfinite(ratio) or not 0 < ratio < 0.5:
        raise ValueError('Chaikin ratio must be finite and in (0, 0.5)')
    if not math.isfinite(simplify_tolerance) or simplify_tolerance < 0:
        raise ValueError('Simplification tolerance must be finite and nonnegative')
    if not iterations and not simplify_tolerance:
        return geom, 'unchanged', ''
    working = geom
    notes = []
    stage = 'source validation'
    try:
        if geom.is_empty or not geom.is_valid or geom.area <= 0:
            notes.append(f'Source repair: {explain_validity(geom)}')
            working = _coerce_polygonal(make_valid(geom), target_geom_type)
            notes.append('Retained polygonal components; nonpolygonal repair fragments excluded')
        else:
            working = _coerce_polygonal(geom, target_geom_type)
        stage = 'Chaikin smoothing'
        result = _chaikin_geom(working, iterations, ratio) if iterations else working
        stage = 'simplification'
        if simplify_tolerance:
            result = result.simplify(simplify_tolerance, preserve_topology=True)
        stage = 'output validation'
        if result.is_empty or not result.is_valid or result.area <= 0:
            notes.append(f'Output repair: {explain_validity(result)}')
            result = make_valid(result)
            notes.append('Retained polygonal components; nonpolygonal repair fragments excluded')
        result = _coerce_polygonal(result, target_geom_type)
        return result, 'repaired' if notes else 'ok', '; '.join(notes)
    except (ValueError, ShapelyError) as exc:
        notes.append(f'{stage}: {exc}; retaining pre-generalization geometry')
        return working, 'fallback', '; '.join(notes)


def _simplification_units(crs: CRS, rules: Sequence[Rule]) -> float:
    """Return meters per projected coordinate unit for configured simplification.

    Args:
        crs: Source polygon coordinate reference system.
        rules: Classification rules containing meter-based tolerances.

    Returns:
        Meters per coordinate unit, or one when simplification is disabled.

    Raises:
        ValueError: If enabled simplification has no uniform linear CRS units.
    """
    if not any(rule.simplify_tolerance_m > 0 for rule in rules):
        return 1.0
    axes = crs.axis_info[:2]
    if not crs.is_projected or len(axes) != 2:
        raise ValueError('simplify_tolerance_m requires a projected CRS')
    factors = [axis.unit_conversion_factor for axis in axes]
    if any(f is None or not math.isfinite(f) or f <= 0 for f in factors) or not math.isclose(*factors):
        raise ValueError('simplify_tolerance_m requires matching linear CRS axis units')
    return factors[0]


def classify(source: Path, output: Path, layer: str, rules: list[Rule]) -> dict:
    """Stream features and atomically publish a multilayer GeoPackage.

    Args:
        source: Existing polygon GeoPackage.
        output: Destination GeoPackage, replaced only on success.
        layer: Source polygon layer name.
        rules: Ordered compiled rules.

    Returns:
        Counts for all classes, rejected areas and unmatched features.
    """
    if not source.is_file() or source.resolve() == output.resolve():
        raise ValueError('Input must exist and differ from output')
    if output.suffix.lower() != '.gpkg' or not output.parent.is_dir():
        raise ValueError('Output must be a .gpkg in an existing directory')
    counts = Counter({r.name: 0 for r in rules})
    rejected = Counter({r.name: 0 for r in rules})
    unmatched = 0
    unchanged = Counter()
    repaired = Counter()
    with tempfile.TemporaryDirectory(prefix='osm-classify-', dir=output.parent) as directory:
        pending = Path(directory) / 'classified.gpkg'
        with fiona.open(source, layer=layer) as src:
            if src.schema['geometry'] not in ('Polygon', 'MultiPolygon') or not src.crs:
                raise ValueError('Expected a polygon layer with a CRS')
            meters_per_unit = _simplification_units(CRS.from_user_input(src.crs), rules)
            schema = {'geometry': src.schema['geometry'], 'properties': dict(src.schema['properties'])}
            if VALUE_FIELD in schema['properties']:
                raise ValueError(f'Source already contains {VALUE_FIELD}')
            schema['properties'][VALUE_FIELD] = 'int'
            for rule in rules:
                with fiona.open(pending, 'w', driver='GPKG', layer=rule.name,
                                crs_wkt=src.crs_wkt, schema=schema, SPATIAL_INDEX='YES'):
                    pass
            buffers = {r.name: [] for r in rules}
            transformer = Transformer.from_crs(CRS.from_user_input(src.crs), EQUAL_AREA_CRS, always_xy=True)
            def flush(name):
                if buffers[name]:
                    with fiona.open(pending, 'a', layer=name) as dst:
                        dst.writerecords(buffers[name])
                    buffers[name].clear()
            progress = ProgressReporter('Classify OSM polygons', len(src))
            for index, feature in enumerate(src, 1):
                props = dict(feature['properties'])
                tags = osm_tags(props)
                rule = next((r for r in rules if r.matches(tags)), None)
                if rule is None:
                    unmatched += 1
                else:
                    geometry = feature['geometry']
                    if geometry is None:
                        raise ValueError(f'Missing geometry at source FID {feature.id}')
                    if rule.min_area_m2 and not any(t.matches(tags) for t in rule.exemptions):
                        area = transform(transformer.transform, shape(geometry)).area
                        if not math.isfinite(area):
                            raise ValueError(f'Nonfinite area at source FID {feature.id}')
                        if area < rule.min_area_m2:
                            rejected[rule.name] += 1
                            progress.update(index)
                            continue
                    if rule.chaikin_iterations or rule.simplify_tolerance_m:
                        original = shape(geometry)
                        result, status, detail = safe_chaikin_smooth(
                            original, iterations=rule.chaikin_iterations,
                            ratio=rule.chaikin_ratio,
                            target_geom_type=schema['geometry'],
                            simplify_tolerance=rule.simplify_tolerance_m / meters_per_unit)
                        if status == 'fallback':
                            unchanged[rule.name] += 1
                        elif status == 'repaired':
                            repaired[rule.name] += 1
                        if detail:
                            print(f'WARNING: Class {rule.name}, source FID {feature.id}: '
                                  f'{detail}', file=sys.stderr, flush=True)
                        if result is not original:
                            geometry = mapping(result)
                    props[VALUE_FIELD] = rule.value
                    buffers[rule.name].append({'geometry': geometry, 'properties': props})
                    counts[rule.name] += 1
                    if len(buffers[rule.name]) >= BATCH_SIZE:
                        flush(rule.name)
                progress.update(index)
            for rule in rules:
                flush(rule.name)
            progress.finish()
        for rule in rules:
            with fiona.open(pending, layer=rule.name) as result:
                if len(result) != counts[rule.name]:
                    raise ValueError(f'Output count mismatch: {rule.name}')
        pending.replace(output)
    return {'classes': dict(counts), 'area_rejected': dict(rejected), 'unmatched': unmatched,
            'total': sum(counts.values()) + sum(rejected.values()) + unmatched,
            'generalization_skipped': dict(unchanged),
            'generalization_repaired': dict(repaired)}


PERMANENT_WATER_LAYERS = ('water', 'salt_water')
WATER_CLASSES = frozenset((*PERMANENT_WATER_LAYERS, 'intermittent_water'))


def export_water(
    source: Path, output: Path, *, layers: Sequence[str] = PERMANENT_WATER_LAYERS,
    disabled: bool = False,
) -> int:
    """Publish selected classified layers as one water layer for depth tools.

    Args:
        source: Classified GeoPackage containing the selected layers.
        output: Destination GeoPackage with a single layer named water.
        layers: Ordered source layer names to export.
        disabled: Write an empty layer instead of copying features.

    Returns:
        Number of exported polygons.
    """
    if not source.is_file() or source.resolve() == output.resolve():
        raise ValueError('Input must exist and differ from output')
    if output.suffix.lower() != '.gpkg' or not output.parent.is_dir():
        raise ValueError('Output must be a .gpkg in an existing directory')
    if not layers or any(not name.strip() for name in layers) or len(set(layers)) != len(layers):
        raise ValueError('Export layers must be nonempty and unique')
    available = set(fiona.listlayers(source))
    missing = set(layers) - available
    if missing:
        raise ValueError(f'Missing export layers: {sorted(missing)}')
    count = 0
    with tempfile.TemporaryDirectory(prefix='osm-water-', dir=output.parent) as directory:
        pending = Path(directory) / 'water.gpkg'
        with fiona.open(source, layer=layers[0]) as template:
            schema, crs_wkt = template.schema, template.crs_wkt
        with fiona.open(pending, 'w', driver='GPKG', layer='water',
                        schema=schema, crs_wkt=crs_wkt, SPATIAL_INDEX='YES') as dst:
            if not disabled:
                for layer in layers:
                    with fiona.open(source, layer=layer) as src:
                        if src.schema != schema or src.crs_wkt != crs_wkt:
                            raise ValueError(f'Incompatible water layer: {layer}')
                        dst.writerecords({'geometry': f['geometry'],
                                          'properties': dict(f['properties'])} for f in src)
                        count += len(src)
        with fiona.open(pending, layer='water') as result:
            if len(result) != count:
                raise ValueError('Water export count mismatch')
        pending.replace(output)
    return count


def add_cli_arguments(parser: argparse.ArgumentParser) -> None:
    """Register operation-specific command-line arguments."""
    parser.add_argument('input', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--layer')
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--config', type=Path)
    mode.add_argument('--export-water', action='store_true', help='Export selected classification layers to one water layer')
    parser.add_argument('--export-layer', action='append', metavar='NAME',
                        help='Source layer to export (repeatable; defaults to water and salt_water)')
    parser.add_argument('--no-water', action='store_true', help='Export an empty permanent-water layer')
    parser.add_argument('--water-min-area-m2', type=float, help='Override area threshold for water classes')


def execute_cli(args: argparse.Namespace) -> int | None:
    """Execute the operation with parsed arguments and return its original status."""
    try:
        if args.export_water:
            if args.layer is not None or args.water_min_area_m2 is not None:
                raise ValueError('--export-water cannot be combined with classification options')
            count = export_water(args.input, args.output,
                                 layers=args.export_layer or PERMANENT_WATER_LAYERS,
                                 disabled=args.no_water)
            print(f'Exported {count:,} water polygons')
            return 0
        if not args.layer or args.no_water or args.export_layer:
            raise ValueError('Classification requires --layer and does not accept --no-water or --export-layer')
        if args.output.resolve() == args.config.resolve():
            raise ValueError('Output cannot replace configuration')
        config = load_theme_config(args.config, mode="vector")
        rules = [Rule.from_mapping(r) for r in config['classes']]
        if args.water_min_area_m2 is not None:
            area = args.water_min_area_m2
            if not math.isfinite(area) or area < 0:
                raise ValueError('--water-min-area-m2 must be finite and nonnegative')
            rules = [replace(r, min_area_m2=area) if r.name in WATER_CLASSES else r for r in rules]
        stats = classify(args.input, args.output, args.layer, rules)
        print(json.dumps(stats, indent=2), flush=True)
    except (OSError, ValueError, TypeError, ImportError, ConfigError, fiona.errors.FionaError) as exc:
        print(f'ERROR: {exc}', file=sys.stderr)
        return 1
    return 0
