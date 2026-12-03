#!/usr/bin/env python3
"""Estimate shoreline slope for each lake polygon in a GeoPackage and output in a CSV.

Read water polygons from a GeoPackage and sample a DEM-aligned slope raster
whose cell values are **degrees**. Sample points are taken
outside each polygon, approximately normal to its exterior shoreline.

Write a CSV keyed by each GeoPackage feature ID (``fid``).
An empty input layer produces a header-only CSV. Existing CLI flags and CSV
columns are retained, including legacy fields that no longer describe rings.
Potential cleanup:

Item	Cleanup
ring_pixel_count	Rename to sample_positions_in_raster
--outer-m	Remove
--debug-gpkg	Remove
--inner-m	Keep; it controls the landward offset
"""
from __future__ import annotations

import argparse
import csv
import logging
import math
import os
from pathlib import Path
import re
import sys
import tempfile

import fiona
import numpy as np
import rasterio
from pyproj import CRS, Geod, Transformer
from shapely.geometry import Point, shape
from shapely.prepared import prep
from shapely.ops import transform as transform_geom
from shapely.validation import explain_validity
from tqdm import tqdm

LOGGER = logging.getLogger('lakeshore_slope')
WATER_TYPE_TAG_PATTERN = re.compile(r'"water"\s*=>\s*"([^"]+)"')
RIVERBANK_TAG_PATTERN = re.compile(r'"waterway"\s*=>\s*"riverbank"')
ELIGIBLE_WATER_TYPES = {'lake', 'pond', 'reservoir'}

CSV_FIELDNAMES = [
    'fid', 'name', 'water_type', 'status', 'slope_median',
    'slope_p75', 'slope_degrees', 'sample_count',
    'ring_pixel_count', 'valid_fraction', 'dem_coverage_fraction',
    'shoreline_slope_min', 'shoreline_slope_max',
]




def classify_water_feature(properties: dict) -> tuple[str, str]:
    """Classify an OSM polygon for shoreline-slope sampling.

    Args:
        properties: OSM attributes from the GeoPackage, including any
            unexpanded ``other_tags`` values.

    Returns:
        tuple[str, str]: The water subtype and a status indicating whether the
        feature is eligible, excluded, or has an unspecified water subtype.
    """
    additional_tags = str(properties.get('other_tags') or '')
    water_match = WATER_TYPE_TAG_PATTERN.search(additional_tags)
    subtype = (water_match.group(1) if water_match else
               (properties.get('water') or '')).lower().strip()
    if subtype in ELIGIBLE_WATER_TYPES:
        return subtype, 'ELIGIBLE'
    if subtype == 'river' or RIVERBANK_TAG_PATTERN.search(additional_tags):
        return subtype or 'riverbank', 'EXCLUDED_RIVER'
    if subtype:
        return subtype, 'EXCLUDED_TYPE'
    if (properties.get('natural') or '').lower() == 'water':
        return 'unspecified', 'UNSPECIFIED_WATER_TYPE'
    return 'not_water', 'EXCLUDED_TYPE'


def describe_feature_geometry(feature, geometry) -> str:
    """Build an actionable feature identifier for geometry validation errors.

    Args:
        feature: Fiona feature containing a local ID and OSM properties.
        geometry: Shapely geometry, or ``None`` if the geometry is missing.

    Returns:
        str: Feature identifiers and geometry validity details.
    """
    properties = dict(feature['properties'] or {})
    details = [f'fid={feature.id}']
    for field_name in ('name', 'osm_id', 'osm_way_id', 'osm_relation_id'):
        if properties.get(field_name) is not None:
            details.append(f'{field_name}={properties[field_name]!r}')
    if geometry is None:
        details.append('geometry=missing')
    elif geometry.is_empty:
        details.append('geometry=empty')
    elif not geometry.is_valid:
        details.append(f'validity={explain_validity(geometry)}')
    else:
        details.append(f'geometry_type={geometry.geom_type}')
    return ', '.join(details)


def ground_pixel_dimensions_m(
        slope_dataset, x: float, y: float, to_geographic, geodesic
) -> tuple[float, float]:
    """Measure raster pixel dimensions in ground meters near a location.

    Args:
        slope_dataset: Open Rasterio slope dataset with a projected CRS.
        x: Sample location x-coordinate in raster CRS units.
        y: Sample location y-coordinate in raster CRS units.
        to_geographic: Transformer from raster CRS to geographic coordinates.
        geodesic: Geodesic calculator for ground distances.

    Returns:
        tuple[float, float]: Horizontal and vertical pixel lengths in meters.

    Raises:
        ValueError: If either ground distance is nonfinite or nonpositive.
    """
    center_lon, center_lat = to_geographic.transform(x, y)
    east_lon, east_lat = to_geographic.transform(x + slope_dataset.transform.a, y)
    north_lon, north_lat = to_geographic.transform(
        x, y + abs(slope_dataset.transform.e)
    )
    _, _, pixel_width_m = geodesic.inv(center_lon, center_lat, east_lon, east_lat)
    _, _, pixel_height_m = geodesic.inv(center_lon, center_lat, north_lon, north_lat)
    if not all(math.isfinite(length) and length > 0
               for length in (pixel_width_m, pixel_height_m)):
        raise ValueError('Unable to determine positive slope-raster ground pixel sizes')
    return pixel_width_m, pixel_height_m


def exterior_shorelines(geometry):
    """Return the exterior boundary of each polygon component.

    Interior rings represent islands and are excluded from slope estimation.

    Args:
        geometry: Polygon or MultiPolygon water geometry.

    Returns:
        list: Nonempty exterior Shapely line rings.
    """
    polygons = [geometry] if geometry.geom_type == 'Polygon' else list(geometry.geoms)
    return [polygon.exterior for polygon in polygons if polygon.exterior.length > 0]


def sample_landward_shoreline_positions(
        geometry, sample_count: int, offset_crs_units: float
) -> list[tuple[float, float]]:
    """Choose shoreline positions and offset them outward from a lake.

    Candidate positions are distributed by exterior shoreline length. The local
    shoreline tangent determines two candidate normals; the first point not
    covered by the lake is retained. Nearby *other* lakes are not excluded:
    this is a visual terrain signal rather than a hydrological survey.

    Args:
        geometry: Water Polygon or MultiPolygon in the slope raster CRS.
        sample_count: Maximum positions to sample around all exterior rings.
        offset_crs_units: Outward offset expressed in the raster CRS units.

    Returns:
        list[tuple[float, float]]: Sample coordinates outside the polygon.
    """
    shorelines = exterior_shorelines(geometry)
    total_length = sum(shoreline.length for shoreline in shorelines)
    if not total_length:
        return []

    sample_positions = []
    prepared_polygon = prep(geometry)
    spacing = total_length / sample_count
    for index in range(sample_count):
        along_shore_distance = (index + 0.5) * spacing
        shoreline = shorelines[-1]
        for candidate_shoreline in shorelines:
            if along_shore_distance <= candidate_shoreline.length:
                shoreline = candidate_shoreline
                break
            along_shore_distance -= candidate_shoreline.length

        anchor = shoreline.interpolate(along_shore_distance)
        tangent_half_span = min(
            max(shoreline.length * 1e-6, offset_crs_units * 0.2),
            shoreline.length * 0.25,
        )
        before = shoreline.interpolate(max(0.0, along_shore_distance - tangent_half_span))
        after = shoreline.interpolate(min(shoreline.length, along_shore_distance + tangent_half_span))
        tangent_x, tangent_y = after.x - before.x, after.y - before.y
        tangent_length = math.hypot(tangent_x, tangent_y)
        if tangent_length <= 1e-12:
            continue
        normal_x, normal_y = -tangent_y / tangent_length, tangent_x / tangent_length
        for direction in (1, -1):
            sample_x = anchor.x + direction * offset_crs_units * normal_x
            sample_y = anchor.y + direction * offset_crs_units * normal_y
            if not prepared_polygon.covers(Point(sample_x, sample_y)):
                sample_positions.append((sample_x, sample_y))
                break
    return sample_positions


def estimate_shoreline_slopes(gpkg: Path, slope_raster: Path, output: Path, *,
              layer='water', samples=48, inner_m=None, outer_m=None,
              min_valid_fraction=.25, min_samples=8, debug_gpkg=None,
              progress=True) -> list[dict]:
    """Estimate per-feature shoreline slopes and atomically write a CSV.

    For each eligible water polygon, sample slope-raster values at sparse points
    immediately outside its exterior shoreline. Convert sampled slope angles
    to grade for the synthetic-depth model. Invalid or insufficient samples
    produce a status row rather than silently removing the feature.

    Args:
        gpkg: Input GeoPackage containing water polygons and stable local FIDs.
        slope_raster: DEM-aligned, single-band slope raster in degrees.
        output: Output CSV path; existing output is atomically replaced.
        layer: GeoPackage layer name, default ``water``.
        samples: Maximum candidate shoreline positions per polygon.
        inner_m: Landward sample offset in ground meters. By default, twice
            the larger ground pixel dimension at the feature location.
        outer_m: Legacy CLI constraint; must exceed the effective landward
            offset if supplied. No ring is created.
        min_valid_fraction: Minimum fraction of in-bounds samples usable as
            slope measurements.
        min_samples: Minimum number of valid samples for reported statistics.
        debug_gpkg: Unsupported legacy option; providing it raises an error.
        progress: Whether to show a progress bar.

    Returns:
        list[dict]: CSV records, one per input polygon, retaining stable FIDs.

    Raises:
        ValueError: If arguments or input geometry/raster contracts are invalid.
        OSError: If source or output files cannot be accessed.
    """
    if not gpkg.is_file():
        raise ValueError(f'Input GeoPackage not found: {gpkg}')
    if not slope_raster.is_file():
        raise ValueError(f'Slope raster not found: {slope_raster}')
    if output.resolve() in (gpkg.resolve(), slope_raster.resolve()):
        raise ValueError('CSV output cannot overwrite an input file')
    if debug_gpkg is not None:
        raise ValueError('--debug-gpkg is unavailable in sparse sampling mode')
    if samples < 1 or min_samples < 1 or min_samples > samples:
        raise ValueError('--samples must be positive and >= --min-samples')
    if not 0 <= min_valid_fraction <= 1:
        raise ValueError('--min-valid-fraction must be in [0, 1]')
    if inner_m is not None and (not math.isfinite(inner_m) or inner_m <= 0):
        raise ValueError('--inner-m must be positive and finite')
    if outer_m is not None and (not math.isfinite(outer_m) or outer_m <= 0):
        raise ValueError('--outer-m must be positive and finite')
    if inner_m is not None and outer_m is not None and outer_m <= inner_m:
        raise ValueError('--outer-m must exceed --inner-m')
    if layer not in fiona.listlayers(gpkg):
        raise ValueError(f'Layer {layer!r} not found in {gpkg}')

    with rasterio.open(slope_raster) as slope_dataset, fiona.open(gpkg, layer=layer) as water_layer:
        if slope_dataset.count != 1 or slope_dataset.crs is None or water_layer.crs is None:
            raise ValueError('Expected single-band slope raster and CRS on both inputs')
        if not CRS.from_user_input(slope_dataset.crs).is_projected:
            raise ValueError('Slope raster must have a projected CRS')
        if abs(slope_dataset.transform.b) > 1e-10 or abs(slope_dataset.transform.d) > 1e-10:
            raise ValueError('Rotated/sheared slope raster is unsupported')
        to_slope_crs = Transformer.from_crs(water_layer.crs, slope_dataset.crs, always_xy=True)
        to_geographic = Transformer.from_crs(slope_dataset.crs, 'EPSG:4326', always_xy=True)
        geodesic = Geod(ellps='WGS84')
        csv_rows = []
        seen_feature_ids = set()
        features_with_progress = tqdm(water_layer, total=len(water_layer), desc='Lake shore slopes', unit='lake',
                        file=sys.stdout, mininterval=.3, disable=not progress)
        for feature in features_with_progress:
            source_geometry = shape(feature['geometry']) if feature['geometry'] else None
            if source_geometry is None or source_geometry.is_empty or not source_geometry.is_valid or source_geometry.geom_type not in ('Polygon', 'MultiPolygon'):
                raise ValueError(f'Invalid or missing polygon: {describe_feature_geometry(feature, source_geometry)}')
            feature_id = int(feature.id)
            if feature_id in seen_feature_ids:
                raise ValueError(f'Duplicate GeoPackage fid={feature_id}')
            seen_feature_ids.add(feature_id)
            properties = dict(feature['properties'] or {})
            water_subtype, classification = classify_water_feature(properties)
            csv_row = dict.fromkeys(CSV_FIELDNAMES, '')
            csv_row.update(fid=feature_id, name=properties.get('name') or '', water_type=water_subtype,
                       status=classification, sample_count=0, ring_pixel_count=0,
                       valid_fraction=0.0, dem_coverage_fraction=0.0)
            if classification.startswith('EXCLUDED'):
                csv_rows.append(csv_row)
                continue
            projected_geometry = transform_geom(to_slope_crs.transform, source_geometry)
            representative_point = projected_geometry.representative_point()
            x = min(max(representative_point.x, slope_dataset.bounds.left), slope_dataset.bounds.right)
            y = min(max(representative_point.y, slope_dataset.bounds.bottom), slope_dataset.bounds.top)
            pixel_width_m, pixel_height_m = ground_pixel_dimensions_m(slope_dataset, x, y, to_geographic, geodesic)
            max_ground_pixel_m = max(pixel_width_m, pixel_height_m)
            sample_offset_m = inner_m if inner_m is not None else 2 * max_ground_pixel_m
            if outer_m is not None and sample_offset_m >= outer_m:
                raise ValueError(f'fid={feature_id}: sample offset {sample_offset_m:.2f} m must be less than --outer-m {outer_m:.2f} m')
            crs_units_per_meter = math.sqrt(abs(slope_dataset.transform.a * slope_dataset.transform.e) / (pixel_width_m * pixel_height_m))
            candidate_positions = sample_landward_shoreline_positions(projected_geometry, samples, sample_offset_m * crs_units_per_meter)
            in_bounds_positions = [(px, py) for px, py in candidate_positions if slope_dataset.bounds.left <= px < slope_dataset.bounds.right
                      and slope_dataset.bounds.bottom < py <= slope_dataset.bounds.top]
            csv_row['dem_coverage_fraction'] = round(len(in_bounds_positions) / len(candidate_positions), 6) if candidate_positions else 0.0
            if not in_bounds_positions:
                csv_row['status'] = 'OUTSIDE_DEM' if candidate_positions else 'NO_LAND_RING'
                csv_rows.append(csv_row)
                continue
            # Sample sparse positions directly; do not rasterize the polygon or
            # load the entire slope raster into memory.
            slope_angles_deg = np.asarray([arr[0] for arr in slope_dataset.sample(in_bounds_positions, indexes=1, masked=True)
                                       if not np.ma.is_masked(arr[0]) and np.isfinite(arr[0])
                                       and 0 <= arr[0] < 90], dtype=np.float64)
            csv_row['sample_count'] = len(slope_angles_deg)
            csv_row['ring_pixel_count'] = len(in_bounds_positions)  # legacy name; now counts in-bounds samples
            csv_row['valid_fraction'] = round(len(slope_angles_deg) / len(in_bounds_positions), 6)
            if len(slope_angles_deg) < min_samples or csv_row['valid_fraction'] < min_valid_fraction:
                csv_row['status'] = 'INSUFFICIENT_SAMPLES'
            else:
                slope_grades = np.tan(np.deg2rad(slope_angles_deg))
                csv_row.update(slope_median=round(float(np.median(slope_grades)), 7),
                           slope_p75=round(float(np.percentile(slope_grades, 75)), 7),
                           slope_degrees=round(float(np.median(slope_angles_deg)), 4),
                           shoreline_slope_min=round(float(slope_grades.min()), 7),
                           shoreline_slope_max=round(float(slope_grades.max()), 7),
                           status=('OK_PARTIAL_DEM' if csv_row['dem_coverage_fraction'] < .999
                                   else 'OK_UNSPECIFIED_TYPE' if classification == 'UNSPECIFIED_WATER_TYPE'
                                   else 'OK'))
            csv_rows.append(csv_row)
            LOGGER.info('fid=%s %s samples=%s slope=%s', feature_id, csv_row['status'], csv_row['sample_count'], csv_row['slope_median'])
        if not csv_rows:
            print(f'LakeShoreSlope: layer {layer!r} contains no water polygons; '
                  'writing a header-only CSV (normal empty input).', flush=True)

    output.parent.mkdir(parents=True, exist_ok=True)
    temporary_csv_path = None
    try:
        with tempfile.NamedTemporaryFile(mode='w', newline='', encoding='utf-8',
                                         prefix=output.stem + '.', suffix='.tmp',
                                         dir=output.parent, delete=False) as temporary_csv_file:
            temporary_csv_path = Path(temporary_csv_file.name)
            csv_writer = csv.DictWriter(temporary_csv_file, fieldnames=CSV_FIELDNAMES)
            csv_writer.writeheader()
            csv_writer.writerows(csv_rows)
        os.replace(temporary_csv_path, output)
    finally:
        if temporary_csv_path is not None:
            temporary_csv_path.unlink(missing_ok=True)
    return csv_rows


def add_cli_arguments(parser: argparse.ArgumentParser) -> None:
    """Register operation-specific command-line arguments."""
    parser.add_argument('input_gpkg', type=Path)
    parser.add_argument('slope_raster', type=Path, help='slope raster in degrees (DEM-aligned)')
    parser.add_argument('output_csv', type=Path)
    parser.add_argument('--layer', default='water')
    parser.add_argument('--samples', type=int, default=48, help='Maximum shoreline sample positions (default: 48)')
    parser.add_argument('--inner-m', type=float, default=None,
                   help='Landward sample offset in ground meters (default: two slope-raster pixels)')
    parser.add_argument('--outer-m', type=float, default=None,
                   help='Compatibility option; must exceed inner offset if supplied. No ring is constructed.')
    parser.add_argument('--min-valid-fraction', type=float, default=0.25)
    parser.add_argument('--min-samples', type=int, default=8)
    parser.add_argument('--debug-gpkg', type=Path,
                   help='Not supported in sparse sampling mode (fails rather than silently omitting output)')
    parser.add_argument('--no-progress', action='store_true')


def execute_cli(args: argparse.Namespace) -> int | None:
    """Execute the operation with parsed arguments and return its original status."""
    logging.getLogger().setLevel(logging.INFO if args.verbose else logging.WARNING)
    try:
        rows = estimate_shoreline_slopes(args.input_gpkg, args.slope_raster, args.output_csv,
                         layer=args.layer, samples=args.samples, inner_m=args.inner_m,
                         outer_m=args.outer_m, min_valid_fraction=args.min_valid_fraction,
                         min_samples=args.min_samples, debug_gpkg=args.debug_gpkg,
                         progress=not args.no_progress)
    except (ValueError, OSError, RuntimeError, rasterio.errors.RasterioError) as exc:
        LOGGER.error('ERROR: %s', exc)
        return 1
    counts = {}
    for row in rows:
        counts[row['status']] = counts.get(row['status'], 0) + 1
    summary = ', '.join(f'{key}={value}' for key, value in sorted(counts.items()))
    print(f'Created {args.output_csv} ({len(rows)} polygons)' +
          (f': {summary}' if summary else ' (header only)'), flush=True)
    return 0
