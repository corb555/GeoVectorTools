#!/usr/bin/env python3
"""Extract OSM features into one or more validated GeoPackage layers.

OSM selection uses repeatable ``--include`` and ``--exclude`` expressions from
``osmium tags-filter``. Polygon-area filtering can exempt features matching
explicit ``--area-exempt-tag KEY=VALUE`` arguments. Exemptions are OR matches.

Examples:
    High-resolution water extraction::

        osm-to-gpkg input.osm.pbf water.gpkg \
            --layer multipolygons --name water --t-srs EPSG:3857 \
            --include a/natural=water --include a/waterway=riverbank \
            --include a/landuse=reservoir \
            --exclude a/intermittent=yes --exclude 'a/seasonal!=no' \
            --min-area-m2 20000 \
            --area-exempt-tag waterway=riverbank \
            --area-exempt-tag water=river

    Low-resolution profile: bypass OSM extraction while producing the same
    downstream layer contract (a valid empty GeoPackage)::

        osm-to-gpkg input.osm.pbf water.gpkg \
            --name water --t-srs EPSG:3857 --empty-layer MultiPolygon

    ``--empty-layer`` does not read the input OSM path or invoke Osmium/OGR.
    It writes a valid GeoPackage containing zero features of the requested
    geometry type and CRS; the existing destination is replaced on success.

Requires Osmium and ogr2ogr on PATH for extraction, and Fiona, Shapely and
PyProj for GeoPackage processing. Geometry repair is enabled by default.
"""

from __future__ import annotations

import argparse
import math
import re
import time
import shutil
import sqlite3
import subprocess
import sys
import tempfile

import fiona
from shapely.geometry import shape
from shapely.validation import explain_validity
from shapely.ops import transform as shapely_transform
from pyproj import CRS, Transformer
from pathlib import Path


# Temporary Phase 1 defaults, retained only when no explicit exemptions are given.
LEGACY_AREA_EXEMPT_TAGS = (("waterway", "riverbank"), ("water", "river"))
OSM_OTHER_TAG_PATTERN = re.compile(r'"((?:[^"\\]|\\.)*)"\s*=>\s*"((?:[^"\\]|\\.)*)"')

OSM_LAYERS = ("points", "lines", "multilinestrings", "multipolygons", "other_relations")
EMPTY_GEOMETRY_TYPES = ("Point", "MultiPoint", "LineString", "MultiLineString", "Polygon", "MultiPolygon")


class ConversionError(Exception):
    """An actionable extraction or conversion failure."""




class ProgressReporter:
    """Report CLI stage progress with a GUI-friendly carriage-return heartbeat."""

    def __init__(self, label: str, total: int | None = None, interval: float = 1.0):
        self.label = label
        self.total = total
        self.interval = interval
        self.started = time.monotonic()
        self.last = 0.0
        self.current = 0
        self.detail = ""
        print(f"{label}: starting ({total:,} features)" if total is not None
              else f"{label}: starting", flush=True)

    def update(self, current: int | None = None, detail: str = "", *, force: bool = False) -> None:
        if current is not None:
            self.current = current
        if detail:
            self.detail = detail
        now = time.monotonic()
        if not force and now - self.last < self.interval:
            return
        elapsed = max(0.001, now - self.started)
        if self.total is not None:
            pct = 100 * self.current / self.total if self.total else 100.0
            rate = self.current / elapsed
            remaining = (self.total - self.current) / rate if rate else 0
            status = (f"{self.current:,}/{self.total:,} ({pct:.1f}%), "
                      f"{rate:,.0f}/s, ETA {remaining:.0f}s")
        else:
            status = f"elapsed {elapsed:.0f}s"
        suffix = f", {self.detail}" if self.detail else ""
        print(f"{self.label}: {status}{suffix}\r", end="", flush=True)
        self.last = now

    def finish(self, detail: str = "") -> None:
        self.update(self.current, detail, force=True)
        # A newline terminates the progress update and records a final summary.
        print(f"{self.label}: complete in {time.monotonic() - self.started:.1f}s"
              + (f" ({detail})" if detail else ""), flush=True)


def run_command(command: list[str], operation: str) -> None:
    """Run an external command with a heartbeat when the tool is silent.

    Child stdout/stderr remain visible. The heartbeat provides progress during
    otherwise silent external commands.

    Args:
        command: Executable and argv tokens without shell interpretation.
        operation: Human-readable processing stage shown in logs.

    Raises:
        ConversionError: If the command cannot start or exits unsuccessfully.
    """
    print(f"{operation}: {shlex_join(command)}", flush=True)
    progress = ProgressReporter(operation)
    try:
        with subprocess.Popen(command) as process:
            while True:
                try:
                    returncode = process.wait(timeout=5)
                    break
                except subprocess.TimeoutExpired:
                    progress.update()
    except OSError as exc:
        raise ConversionError(f"{operation} could not start: {exc}") from exc
    progress.finish()
    if returncode != 0:
        raise ConversionError(f"{operation} failed (exit {returncode}): {shlex_join(command)}")


def shlex_join(parts: list[str]) -> str:
    import shlex
    return shlex.join(parts)


def validate_geopackage(path: Path, layer: str, *, require_valid: bool = True, allow_empty: bool = False) -> int:
    """Validate the layer, geometries, and declared geometry type before publishing.

    With ``--no-make-valid``, invalid source topology is allowed for debugging,
    but missing, empty, or wrong-type geometries are always rejected.

    Args:
        path: Provisional GeoPackage file to inspect.
        layer: Expected feature layer name.
        require_valid: Whether to reject geometries with invalid topology.
        allow_empty: Whether an existing layer may contain zero features.

    Returns:
        Number of validly present features.

    Raises:
        ConversionError: When the output fails structural or geometry validation.
    """
    try:
        with sqlite3.connect(path) as db:
            record = db.execute(
                "SELECT table_name FROM gpkg_contents WHERE table_name=? AND data_type='features'",
                (layer,),
            ).fetchone()
            if record is None:
                raise ConversionError(f"GeoPackage lacks expected feature layer {layer!r}: {path}")
            quoted_layer = '"' + layer.replace('"', '""') + '"'
            feature_count = db.execute(f"SELECT COUNT(*) FROM {quoted_layer}").fetchone()[0]
            if not feature_count and not allow_empty:
                raise ConversionError(
                    f"GeoPackage layer {layer!r} contains zero features; "
                    "check filters and GDAL OSM layer selection"
                )

        invalid = []
        progress = ProgressReporter("Validate GeoPackage", feature_count)
        with fiona.open(path, layer=layer) as source_layer:
            declared_geometry_type = source_layer.schema.get("geometry", "Unknown")
            for checked_count, feature in enumerate(source_layer, 1):
                progress.update(checked_count)
                properties = feature["properties"]
                context = f"fid={feature.id}"
                if properties:
                    for key in ("osm_id", "name"):
                        if properties.get(key) is not None:
                            context += f", {key}={properties[key]!r}"
                if feature["geometry"] is None:
                    raise ConversionError(f"Missing geometry in layer {layer!r}: {context}")
                try:
                    geometry = shape(feature["geometry"])
                except (TypeError, ValueError) as exc:
                    raise ConversionError(f"Unreadable geometry: {context}: {exc}") from exc
                if geometry.is_empty:
                    raise ConversionError(f"Empty geometry in layer {layer!r}: {context}")
                if (declared_geometry_type not in ("Unknown", "GeometryCollection", "Any")
                        and geometry.geom_type != declared_geometry_type):
                    raise ConversionError(
                        f"Geometry type mismatch in layer {layer!r}: {context}, "
                        f"expected {declared_geometry_type}, got {geometry.geom_type}"
                    )
                if not geometry.is_valid:
                    if len(invalid) < 5:
                        invalid.append(f"{context}: {explain_validity(geometry)}")
        progress.finish(f"checked {progress.current:,} geometries")
        if invalid:
            examples = "; ".join(invalid)
            if require_valid:
                raise ConversionError(
                    f"Invalid geometry after conversion in layer {layer!r} "
                    f"(first {len(invalid)}): {examples}"
                )
            print(f"⚠️ WARNING: --no-make-valid: retained invalid geometries: {examples}",
                  file=sys.stderr)
        return feature_count
    except (sqlite3.DatabaseError, OSError, fiona.errors.FionaError) as exc:
        raise ConversionError(f"Could not validate GeoPackage {path}: {exc}") from exc



def parse_area_exempt_tags(expressions: list[str]) -> tuple[tuple[str, str], ...]:
    """Parse explicit KEY=VALUE exemptions, rejecting malformed expressions.

    Args:
        expressions: Repeatable CLI tag tests; any matching test exempts a polygon.

    Returns:
        Tuple of (key, value) tests with their original case preserved.

    Raises:
        ConversionError: If a tag test lacks a nonempty key or value.
    """
    result = []
    for expression in expressions:
        key, separator, value = expression.partition("=")
        if not separator or not key.strip() or not value.strip():
            raise ConversionError(
                f"Invalid --area-exempt-tag {expression!r}; expected KEY=VALUE"
            )
        result.append((key.strip(), value.strip()))
    return tuple(result)


def matches_area_exemption(
        properties: dict, exempt_tags: tuple[tuple[str, str], ...],
) -> bool:
    """Return whether a feature matches any configured area-filter exemption.

    GDAL OSM places common tags in named columns and others in ``other_tags``
    as ``"key"=>"value"`` pairs. The caller chooses all exemption tags; this
    generic matcher has no knowledge of water or river feature types.

    Args:
        properties: OSM feature properties from Fiona.
        exempt_tags: OR-combined key/value comparisons.

    Returns:
        True when at least one exemption matches a feature property.
    """
    if not exempt_tags:
        return False
    for key, value in exempt_tags:
        column_value = properties.get(key)
        if column_value is not None and str(column_value) == value:
            return True
    other_tags = str(properties.get("other_tags") or "")
    embedded_tags = dict(OSM_OTHER_TAG_PATTERN.findall(other_tags))
    return any(embedded_tags.get(key) == value for key, value in exempt_tags)



def remove_small_polygons(
        path: Path, layer: str, min_area_m2: float,
        exempt_tags: tuple[tuple[str, str], ...],
) -> tuple[int, int, int]:
    """Delete polygons below an area threshold unless they match exempt tags.

    OGR has already assembled multipolygon relations. Areas include holes and
    disjoint components and are computed in EPSG:6933, even for a source layer
    in EPSG:3857. Original GeoPackage FIDs are retained for downstream joins.

    Args:
        path: Existing GeoPackage to modify in place.
        layer: Polygon layer name.
        min_area_m2: Minimum equal-area polygon size in square meters.
        exempt_tags: OR-combined key/value exemptions, independent of feature type.

    Returns:
        Tuple of (processed, retained, removed) feature counts.
    """
    if min_area_m2 <= 0:
        return (0, 0, 0)
    excluded_feature_ids: list[int] = []
    processed_count = retained_count = exempt_count = 0
    with sqlite3.connect(path) as db:
        quoted_layer = '"' + layer.replace('"', '""') + '"'
        total = db.execute(f"SELECT COUNT(*) FROM {quoted_layer}").fetchone()[0]
    progress = ProgressReporter("Area filtering", total)
    with fiona.open(path, layer=layer) as source_layer:
        if not source_layer.crs:
            raise ConversionError("Area filtering requires a GeoPackage CRS.")
        if source_layer.schema.get("geometry", "Unknown") not in ("Polygon", "MultiPolygon", "Unknown"):
            raise ConversionError("--min-area-m2 requires a polygon GeoPackage layer.")
        transformer = Transformer.from_crs(CRS.from_user_input(source_layer.crs),
                                           CRS.from_epsg(6933), always_xy=True)
        for feature in source_layer:
            processed_count += 1
            properties = dict(feature["properties"] or {})
            if matches_area_exemption(properties, exempt_tags):
                retained_count += 1
                exempt_count += 1
            else:
                if feature["geometry"] is None:
                    raise ConversionError(f"Missing geometry at fid={feature.id}.")
                geometry = shape(feature["geometry"])
                if geometry.is_empty or not geometry.is_valid:
                    raise ConversionError(f"Invalid geometry at fid={feature.id}; cannot filter by area.")
                area_m2 = shapely_transform(transformer.transform, geometry).area
                if not math.isfinite(area_m2):
                    raise ConversionError(f"Non-finite area at fid={feature.id}.")
                if area_m2 < min_area_m2:
                    excluded_feature_ids.append(int(feature.id))
                else:
                    retained_count += 1
            progress.update(processed_count, f"keep {retained_count:,}, remove {len(excluded_feature_ids):,}")
    progress.finish(f"keep {retained_count:,}, remove {len(excluded_feature_ids):,}")

    if not retained_count:
        print(f"No polygons meet the {min_area_m2:g} m² threshold; "
              "publishing an empty layer.", flush=True)

    if excluded_feature_ids:
        if shutil.which("ogrinfo") is None:
            raise ConversionError("Required executable not found on PATH: ogrinfo")
        quoted_layer = '"' + layer.replace('"', '""') + '"'
        # OGR registers the spatial functions needed by GeoPackage triggers.
        # Bound each SQL statement to preserve compatibility with GDAL versions
        # that do not support reading a statement from a file.
        batch_size = 500
        deleting = ProgressReporter("Remove excluded polygons", len(excluded_feature_ids))
        for start in range(0, len(excluded_feature_ids), batch_size):
            batch = excluded_feature_ids[start:start + batch_size]
            ids = ",".join(map(str, batch))
            sql = f"DELETE FROM {quoted_layer} WHERE fid IN ({ids})"
            run_command(["ogrinfo", "-update", "-dialect", "SQLite", "-sql", sql, str(path)],
                        "Remove excluded polygons")
            deleting.update(start + len(batch))
        deleting.finish()
    print(f"Area filter: {processed_count:,} source, {retained_count:,} retained "
          f"({exempt_count:,} exempt by tag), "
          f"{len(excluded_feature_ids):,} removed below {min_area_m2:g} m²", flush=True)
    return processed_count, retained_count, len(excluded_feature_ids)



def create_empty_geopackage(path: Path, layer: str, crs: str, geometry_type: str) -> None:
    """Create an empty, CRS-defined GeoPackage layer without reading OSM input.

    Include common OSM fields for downstream readers. The caller writes to a
    provisional location and publishes the file only after successful creation.

    Args:
        path: Provisional GeoPackage destination.
        layer: Output layer name.
        crs: Output coordinate reference system.
        geometry_type: Fiona geometry type for the empty layer.
    """
    try:
        spatial_ref = CRS.from_user_input(crs)
    except Exception as exc:
        raise ConversionError(f"Invalid --t-srs for empty layer: {crs!r}: {exc}") from exc
    schema = {
        "geometry": geometry_type,
        "properties": {
            "osm_id": "str",
            "osm_way_id": "str",
            "name": "str",
            "type": "str",
            "natural": "str",
            "landuse": "str",
            "water": "str",
            "waterway": "str",
            "other_tags": "str",
        },
    }
    try:
        with fiona.open(path, "w", driver="GPKG", layer=layer,
                        crs=spatial_ref.to_wkt(), schema=schema,
                        SPATIAL_INDEX="YES"):
            pass
        with sqlite3.connect(path) as db:
            quoted = '"' + layer.replace('"', '""') + '"'
            if db.execute(f"SELECT COUNT(*) FROM {quoted}").fetchone()[0] != 0:
                raise ConversionError("Empty GeoPackage unexpectedly contains features.")
    except (OSError, sqlite3.DatabaseError, fiona.errors.FionaError) as exc:
        raise ConversionError(f"Could not create empty GeoPackage: {exc}") from exc


def convert_osm_to_gpkg(args: argparse.Namespace) -> int:
    """Extract a source layer or create an intentionally empty GeoPackage.

    Args:
        args: Parsed command-line options.

    Returns:
        Number of extracted features, or zero for an empty layer.

    Raises:
        ConversionError: When input, configuration, validation, or conversion fails.
    """
    layers = args.layer or []
    if isinstance(layers, str):
        layers = [layers]
    if len(set(layers)) != len(layers):
        raise ConversionError("Duplicate --layer values.")
    if len(layers) > 1 and (args.name or args.min_area_m2 or args.empty_layer or args.no_water):
        raise ConversionError("Multiple layers cannot use --name, area filtering or empty-layer options.")
    if len(layers) == 1:
        args.layer = layers[0]
        args.name = args.name or args.layer
    elif not layers:
        args.layer = None
    if len(layers) > 1:
        args.name = layers[0]  # Internal validation; actual names remain source names.
        args.layer = layers[0]
    empty_geometry_type = args.empty_layer or ("MultiPolygon" if args.no_water else None)
    explicit_area_exempt_tags = parse_area_exempt_tags(args.area_exempt_tag)
    # Phase 1 only: unchanged CLI retains its historic river exemptions.
    area_exempt_tags = (explicit_area_exempt_tags if args.area_exempt_tag
                        else LEGACY_AREA_EXEMPT_TAGS)
    if not empty_geometry_type:
        if not args.input.is_file():
            raise ConversionError(f"Input OSM file not found: {args.input}")
        if args.input.suffix.lower() not in (".pbf", ".osm"):
            raise ConversionError(f"Input must be an OSM .pbf or .osm file: {args.input}")
    if args.output.suffix.lower() != ".gpkg":
        raise ConversionError(f"Output must end with .gpkg: {args.output}")
    if args.input.resolve() == args.output.resolve():
        raise ConversionError("Input and output must be different files")
    if args.min_area_m2 is not None and (not math.isfinite(args.min_area_m2) or args.min_area_m2 < 0):
        raise ConversionError("--min-area-m2 must be finite and nonnegative.")
    if args.min_area_m2 is not None and args.min_area_m2 > 0 and args.layer != "multipolygons":
        raise ConversionError("--min-area-m2 is supported only with --layer multipolygons.")
    if args.area_exempt_tag and not (args.min_area_m2 is not None and args.min_area_m2 > 0):
        raise ConversionError("--area-exempt-tag requires a positive --min-area-m2.")
    if not args.name or not args.name.strip():
        raise ConversionError("--name must not be empty")
    if args.empty_layer and args.no_water:
        raise ConversionError("--empty-layer cannot be combined with legacy --no-water.")
    if empty_geometry_type:
        if args.no_water and args.layer != "multipolygons":
            raise ConversionError("--no-water requires --layer multipolygons.")
        if not args.t_srs:
            raise ConversionError("--empty-layer/--no-water requires --t-srs to define the output CRS.")
    else:
        if args.layer is None:
            raise ConversionError("Normal OSM extraction requires --layer.")
        if not args.include:
            raise ConversionError("At least one --include expression is required unless --empty-layer is set.")
    for label, expressions in (("--include", args.include), ("--exclude", args.exclude)):
        if any(not expr.strip() or expr.startswith("-") for expr in expressions):
            raise ConversionError(f"{label} requires nonempty Osmium filter expressions")
    for option in args.lco:
        if "=" not in option or not option.split("=", 1)[0].strip():
            raise ConversionError(f"Invalid --lco {option!r}; expected NAME=VALUE")
    if not args.output.parent.is_dir():
        raise ConversionError(f"Output directory does not exist: {args.output.parent}")
    if getattr(args, "osm_config", None) is not None and not args.osm_config.is_file():
        raise ConversionError(f"OSM configuration not found: {args.osm_config}")
    if not empty_geometry_type:
        for exe in ("osmium", "ogr2ogr"):
            if shutil.which(exe) is None:
                raise ConversionError(f"Required executable not found on PATH: {exe}")

    # All intermediate and provisional output files stay in a temporary directory.
    # On errors the prior destination remains untouched.
    with tempfile.TemporaryDirectory(prefix="osm-to-gpkg-", dir=args.output.parent) as temp_path:
        temp_dir = Path(temp_path)
        selected_osm_path = temp_dir / "selected.osm.pbf"
        filtered_osm_path = temp_dir / "filtered.osm.pbf"
        provisional_gpkg_path = temp_dir / "output.gpkg"
        if empty_geometry_type:
            print(f"Creating empty {empty_geometry_type} GeoPackage layer {args.name!r}", flush=True)
            create_empty_geopackage(provisional_gpkg_path, args.name, args.t_srs, empty_geometry_type)
            provisional_gpkg_path.replace(args.output)
            print(f"Created {args.output}: layer {args.name!r}, {empty_geometry_type}, 0 features", flush=True)
            return 0

        # Preserve geometry members needed for relation assembly but remove tags
        # from members not matching the caller's selection expressions. This
        # avoids exporting unmatched member ways as independent features.
        run_command(["osmium", "tags-filter", "--remove-tags", str(args.input),
             *args.include, "-o", str(selected_osm_path)], "Select OSM features")
        conversion_input_path = selected_osm_path
        if args.exclude:
            run_command(["osmium",  "tags-filter", "--invert-match", str(selected_osm_path), *args.exclude,
                 "-o", str(filtered_osm_path)], "Exclude OSM features")
            conversion_input_path = filtered_osm_path
        command = ["ogr2ogr", "-f", "GPKG", str(provisional_gpkg_path), str(conversion_input_path), *layers, "-nlt", "PROMOTE_TO_MULTI"]
        if getattr(args, "osm_config", None) is not None:
            command.extend(["-oo", f"CONFIG_FILE={args.osm_config}"])
        if len(layers) == 1:
            command.extend(["-nln", args.name])
        if args.t_srs:
            command.extend(["-t_srs", args.t_srs])
        if not args.no_make_valid:
            command.append("-makevalid")
        for lco in (args.lco or ["SPATIAL_INDEX=YES"]):
            command.extend(["-lco", lco])
        run_command(command, "Convert to GeoPackage")
        feature_count = sum(validate_geopackage(
            provisional_gpkg_path, name, require_valid=not args.no_make_valid, allow_empty=True
        ) for name in (layers if len(layers) > 1 else [args.name]))
        if args.min_area_m2:
            _, feature_count, _ = remove_small_polygons(provisional_gpkg_path, args.name, args.min_area_m2, area_exempt_tags)
        print("Publish GeoPackage: replacing destination", flush=True)
        provisional_gpkg_path.replace(args.output)
    print(f"Created {args.output}: {feature_count:,} features across {len(layers)} layer(s)")
    return feature_count


def add_cli_arguments(parser: argparse.ArgumentParser) -> None:
    """Register operation-specific command-line arguments."""
    parser.add_argument("input", type=Path, help="Source .osm.pbf (or .osm) file")
    parser.add_argument("output", type=Path, help="Destination .gpkg file (replaced on success)")
    parser.add_argument("--include", action="append", default=[], metavar="OSMIUM_EXPR",
                        help="Osmium tags-filter expression; repeat for OR matches")
    parser.add_argument("--exclude", action="append", default=[], metavar="OSMIUM_EXPR",
                        help="Osmium invert-match expression; repeat for OR exclusions")
    parser.add_argument("--layer", action="append", choices=OSM_LAYERS,
                        help="GDAL OSM source layer")
    parser.add_argument("--name", help="Output layer name (single-layer extraction only)")
    parser.add_argument("--osm-config", type=Path, help="Optional GDAL OSM driver configuration file")
    parser.add_argument("--t-srs", metavar="SRS", help="Optional target CRS, e.g. EPSG:3857")
    parser.add_argument("--no-make-valid", action="store_true",
                        help="Disable default GDAL geometry repair (retain invalid source geometry for debugging)")
    parser.add_argument("--lco", action="append", default=[], metavar="NAME=VALUE",
                        help="GDAL GeoPackage layer creation option (repeatable)")
    parser.add_argument("--min-area-m2", type=float, default=None,
                        help="Minimum ground area (m²) for retained polygons after "
                             "multipolygon assembly. Default: no area filtering.")
    parser.add_argument("--area-exempt-tag", action="append", default=[], metavar="KEY=VALUE",
                        help="Keep polygons matching this OSM tag regardless of area; "
                             "repeatable (OR). Overrides temporary legacy river exemptions. "
                             "Requires --min-area-m2. Tags may be in dedicated attributes "
                             "or GDAL other_tags.")
    parser.add_argument("--empty-layer", choices=EMPTY_GEOMETRY_TYPES, metavar="GEOMETRY",
                        help="Create an empty GeoPackage layer of this geometry type instead "
                             "of extracting OSM data. Requires --name and --t-srs.")
    parser.add_argument("--no-water", "--no_water", dest="no_water", action="store_true",
                        help="Deprecated: create an empty MultiPolygon layer named by --name. "
                             "Requires --layer multipolygons and --t-srs; use --empty-layer MultiPolygon.")


def execute_cli(args: argparse.Namespace) -> int | None:
    """Execute the operation with parsed arguments and return its original status."""
    try:
        convert_osm_to_gpkg(args)
    except ConversionError as exc:
        print(f"❌ ERROR: {exc}", file=sys.stderr)
        return 1
    return 0
