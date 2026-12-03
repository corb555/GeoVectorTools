#!/usr/bin/env python3
"""Generate illustrative lake and river depths from mapped water polygons.

Create a synthetic bathymetry raster when measured depth data is unavailable.
Lake depths increase smoothly away from shore, with lake size and estimated
shoreline slope influencing the deepest water. Choose a curved basin or a
broad, flat-bottomed basin to control the resulting underwater shape.

The output is suitable for shaded or colorized cartographic water rendering,
not navigation, hydrologic modeling, or measured bathymetry. Rivers receive
a constant synthetic depth.

Technical:
    Lake basins use a normalized Poisson solution on each entire source
    polygon before clipping to the output DEM extent. A cap limits estimated
    maximum depth. Output is a DEM-aligned float32 GeoTIFF with NoData on land.
    Requires NumPy, SciPy, Rasterio, Fiona, Shapely, and PyProj."""
from __future__ import annotations

import argparse
import csv
import math
import os
import sys
from pathlib import Path
import tempfile

from tqdm import tqdm

import fiona
import numpy as np
import rasterio
from pyproj import Geod, Transformer
from rasterio.features import rasterize
from rasterio.transform import from_origin
from rasterio.windows import from_bounds, Window
from rasterio.warp import reproject, Resampling
from scipy.sparse.linalg import LinearOperator, cg
from shapely.geometry import shape, mapping
from shapely.ops import transform as geometry_transform

NODATA = -9999.0
DEFAULT_SLOPE = 0.02


def lake_max_depth(geom, slope, ground_per_map, *, depth_cap, depth_scale):
    """Estimate a lake's maximum synthetic depth from its size and shoreline slope.
    
    The depth cap limits the result; it does not assign measured bathymetry.
    
    Technical:
        Uses the characteristic radius ``sqrt(area / pi)`` converted to ground
        meters, multiplied by slope and ``depth_scale``."""
    if not 0 <= slope < 20 or not math.isfinite(slope):
        raise ValueError(f"Invalid shoreline slope: {slope}")
    if geom.area <= 0 or not math.isfinite(geom.area):
        raise ValueError("Lake polygon has invalid area")
    radius_m = math.sqrt(geom.area / math.pi) * ground_per_map
    return min(depth_cap, slope * radius_m * depth_scale)


# =============================================================================
# Basin Profile 1: The Original Power-Curve Implementation
# =============================================================================
def rounded_basin_field_roundness(potential, wet, *, roundness=2.0):
    """Shape a lake basin with continuously curved depth transitions.
    
    The shoreline stays at zero depth while the interior deepens smoothly.
    
    Technical:
        Uses the power curve ``1 - (1 - u) ** roundness`` on normalized
        Poisson potential; the curve preserves the endpoints."""
    peak = float(np.max(potential[wet]))
    if not math.isfinite(peak) or peak <= 0:
        raise ValueError("Cannot normalize Poisson field for this lake")
    u = np.clip(potential / peak, 0.0, 1.0)
    rounded = -np.expm1(roundness * np.log1p(-np.minimum(u, 1.0 - 1e-15)))
    rounded[u >= 1.0] = 1.0
    rounded[~wet] = 0.0
    return rounded


# =============================================================================
# Basin Profile 2: The Sediment Plateau Implementation
# =============================================================================
def rounded_basin_field_plateau(potential, wet, *, plateau_ratio=0.55):
    """Shape a lake basin with a flat deep floor.
    
    The floor begins once the normalized potential reaches ``plateau_ratio``;
    shallower regions transition smoothly from the shoreline.
    
    Technical:
        Uses a quadratic ease-out ``2*s - s*s`` after scaling potential by
        ``plateau_ratio``; values beyond the threshold are one."""
    peak = float(np.max(potential[wet]))
    if not math.isfinite(peak) or peak <= 0:
        raise ValueError("Cannot normalize Poisson field for this lake")

    u = np.clip(potential / peak, 0.0, 1.0)
    s = np.clip(u / plateau_ratio, 0.0, 1.0)

    # Quadratic ease-out to zero derivative at s = 1.0
    rounded = 2.0 * s - s * s
    rounded[~wet] = 0.0
    return rounded


def physical_scale(ref, x, y):
    """Estimate ground meters per coordinate unit near a location.
    
    Technical:
        Converts two local 100-unit offsets through geographic coordinates
        and computes geodesic distances on WGS84."""
    xy_to_ll = Transformer.from_crs(ref.crs, 4326, always_xy=True)
    geo = Geod(ellps="WGS84")
    lon, lat = xy_to_ll.transform(x, y)
    lon_x, lat_x = xy_to_ll.transform(x + 100, y)
    lon_y, lat_y = xy_to_ll.transform(x, y + 100)
    _, _, dx = geo.inv(lon, lat, lon_x, lat_x)
    _, _, dy = geo.inv(lon, lat, lon_y, lat_y)
    return math.sqrt((dx / 100) * (dy / 100))


def poisson_basin(mask: np.ndarray, cell_m: float) -> np.ndarray:
    """Calculate a smoothly varying interior basin field from a water mask.
    
    Technical:
        Solves ``-Laplace(u) = 1`` with zero potential at the shoreline using
        a sparse conjugate-gradient operator."""
    h, w = mask.shape
    count = int(mask.sum())
    out = np.zeros(mask.shape, np.float64)
    if count == 0:
        return out
    idx = np.full((h, w), -1, np.int32)
    idx[mask] = np.arange(count, dtype=np.int32)
    diag = np.full(count, 4.0, dtype=np.float64)
    row, col = np.nonzero(mask)
    neighbors = []
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        ny, nx = row + dy, col + dx
        valid = (ny >= 0) & (ny < h) & (nx >= 0) & (nx < w)
        neighbor_idx = np.full(count, -1, dtype=np.int32)
        neighbor_idx[valid] = idx[ny[valid], nx[valid]]
        neighbors.append(neighbor_idx)

    def matvec(v):
        ans = diag * v
        for n in neighbors:
            good = n >= 0
            ans[good] -= v[n[good]]
        return ans

    op = LinearOperator((count, count), matvec=matvec, dtype=np.float64)
    prec = LinearOperator((count, count), matvec=lambda v: v / 4.0, dtype=np.float64)
    answer, info = cg(op, np.full(count, cell_m**2), M=prec,
                      rtol=1e-5, atol=0, maxiter=3000)
    if info != 0:
        raise RuntimeError(f"Poisson basin did not converge (solver info={info}, cells={count}).")
    out[mask] = np.maximum(answer, 0.0)
    return out


def basin_depth(geom, slope, ref, *, grid_m, max_cells, depth_cap,
                depth_scale=0.3, basin_profile="plateau",
                basin_roundness=2.0, plateau_ratio=0.55):
    """Calculate one lake's complete synthetic depth basin.
    
    Produces a depth field that increases from shoreline to an estimated
    maximum, with the selected rounded or plateau-shaped interior.
    
    Technical:
        Solves on the entire lake polygon, optionally increasing solver cell
        size to honor ``max_cells``, then returns depth and spatial transform."""
    if geom.is_empty or not geom.is_valid:
        raise ValueError("Invalid polygon geometry")
    x0, y0, x1, y1 = geom.bounds
    px = (x0 + x1) / 2
    py = (y0 + y1) / 2
    ground_per_map = physical_scale(ref, px, py)
    width_m, height_m = (x1 - x0) * ground_per_map, (y1 - y0) * ground_per_map
    cell_m = max(grid_m, math.sqrt(max(1, width_m * height_m) / max_cells))
    cell_map = cell_m / ground_per_map
    margin = 2 * cell_map
    left, top = x0 - margin, y1 + margin
    width = max(4, math.ceil((x1 - x0 + 2 * margin) / cell_map))
    height = max(4, math.ceil((y1 - y0 + 2 * margin) / cell_map))
    tx = from_origin(left, top, cell_map, cell_map)
    wet = rasterize([(mapping(geom), 1)], out_shape=(height, width),
                    transform=tx, fill=0, dtype='uint8').astype(bool)
    if not wet.any():
        raise ValueError("Lake too small for basin solver grid; reduce --grid-m")
    u = poisson_basin(wet, cell_m)
    maximum_depth = lake_max_depth(geom, slope, ground_per_map,
                                   depth_cap=depth_cap, depth_scale=depth_scale)

    if basin_profile == "roundness":
        shaped = rounded_basin_field_roundness(u, wet, roundness=basin_roundness)
    elif basin_profile == "plateau":
        shaped = rounded_basin_field_plateau(u, wet, plateau_ratio=plateau_ratio)
    else:
        raise ValueError(f"Unknown basin profile: {basin_profile}")

    depth = maximum_depth * shaped
    return depth.astype('float32'), tx, cell_m


def select_slope(row, min_samples, default_slope):
    """Select a trustworthy shoreline slope or its configured fallback.
    
    Technical:
        Returns both the slope and a provenance string. Missing, malformed,
        or insufficiently sampled records use ``default_slope``."""
    if row is None:
        return default_slope, 'missing slope record'
    try:
        count = int(row['sample_count'])
    except (TypeError, ValueError):
        count = 0
    if count < min_samples:
        return default_slope, f'insufficient samples ({count} < {min_samples})'
    try:
        slope = float(row['slope_median'])
    except (TypeError, ValueError):
        return default_slope, 'missing/unparseable slope'
    if not math.isfinite(slope) or not 0 <= slope < 20:
        return default_slope, 'invalid slope value'
    return slope, 'measured'


def load_slopes(csv_path):
    """Load shoreline-slope measurements for water features.
    
    Technical:
        Reads a CSV keyed by polygon feature ID and rejects missing required
        columns or duplicate IDs."""
    with open(csv_path, newline='', encoding='utf-8') as handle:
        rd = csv.DictReader(handle)
        required = {'fid', 'status', 'slope_median', 'sample_count'}
        if not required.issubset(rd.fieldnames or []):
            missing = sorted(required - set(rd.fieldnames or []))
            raise ValueError(f"Slope CSV missing columns: {missing}")
        out = {}
        for row in rd:
            fid = int(row['fid'])
            if fid in out:
                raise ValueError(f"Duplicate fid={fid} in slope CSV")
            out[fid] = row
        return out


def _feature_window(ref, geom):
    """Find the output raster window intersecting a water polygon.
    
    Technical:
        Clips the polygon bounds to the reference raster grid with a small
        two-cell margin."""
    bounds = geom.bounds
    raw = from_bounds(*bounds, transform=ref.transform)
    r0 = max(0, math.floor(raw.row_off) - 2)
    c0 = max(0, math.floor(raw.col_off) - 2)
    r1 = min(ref.height, math.ceil(raw.row_off + raw.height) + 2)
    c1 = min(ref.width, math.ceil(raw.col_off + raw.width) + 2)
    if r0 >= r1 or c0 >= c1:
        return None
    return Window(c0, r0, c1 - c0, r1 - r0)


def _write_water_patch(dst, window, native_mask, values, *, fid, overlap_policy="max-depth"):
    """Write a lake or river depth patch to the output raster.
    
    Technical:
        Merges overlapping water polygons using maximum depth or raises an
        error according to the chosen overlap policy."""
    old = dst.read(1, window=window)
    existing = old != NODATA
    overlap = existing & native_mask
    overlap_count = int(np.count_nonzero(overlap))
    if overlap_count and overlap_policy == "error":
        r, c = np.nonzero(overlap)
        raise ValueError(
            f"Water geometry overlaps previously written polygons: fid={fid}, "
            f"overlap_pixels={overlap_count}, "
            f"raster_row={int(window.row_off) + int(r[0])}, "
            f"raster_col={int(window.col_off) + int(c[0])}. "
            "Inspect the water GeoPackage for intersecting features, or use "
            "--overlap-policy max-depth to merge overlapping pixels."
        )
    if overlap_count and overlap_policy == "max-depth":
        old[overlap] = np.maximum(old[overlap], values[overlap])
    new_pixels = native_mask & ~existing
    old[new_pixels] = values[new_pixels]
    dst.write(old, 1, window=window)
    return overlap_count


def lake_synthetic_depth(gpkg, slope_csv, reference_dem, output_tif, *, layer='water',
                         grid_m=8.0, max_cells=250_000, depth_cap=35.0, river_depth=5.0,
                         depth_scale=0.3, basin_profile="plateau",
                         basin_roundness=2.0, plateau_ratio=0.55,
                         min_samples=16, default_slope=DEFAULT_SLOPE,
                         overwrite=False, skip_rivers=False,
                         verbose=False, progress=True, overlap_policy="max-depth"):
    """Generate a synthetic depth raster for lakes and rivers.
    
    Use this step to give mapped water bodies a plausible underwater shape without
    bathymetric surveys. Lakes deepen from their shorelines toward their centers;
    large lakes and steeper shoreline slopes can produce greater depths, up to the
    configured cap. The ``plateau`` profile creates a flatter deep basin, while
    ``roundness`` keeps the basin continuously curved. Rivers use one constant
    depth. The resulting raster can be styled in the Hydro-RenderDepth step.
    
    This is an illustrative cartographic model, not a measurement of lake depth.
    The model cannot represent actual underwater channels or bathymetric features.
    
    Configuration:
        grid-m:
            Target basin-solver cell size in ground meters (default 8). Smaller
            cells retain finer shoreline detail but take longer to process. Large
            lakes may use coarser cells to stay within the solver cell limit.
        depth-cap:
            Upper limit on estimated lake depth, in meters (default 35).
            Lower values keep deep water shallower; this does not force every
            lake to reach the cap.
        basin-profile:
            Basin shape: ``plateau`` makes a flat deep floor; ``roundness``
            produces a continuously curved basin. Default: ``plateau``.
        basin-roundness:
            Curvature control for ``roundness`` profiles (default 2). Higher
            values deepen the interior more rapidly away from the shore.
            Ignored when ``basin-profile`` is ``plateau``.
        plateau-ratio:
            Fraction of the normalized basin potential at which the flat floor
            begins (default 0.55). Lower values produce a broader flat floor;
            higher values leave more sloping basin sides. Range: 0–1, exclusive of 0.
        river-depth:
            Constant synthetic depth of river polygons, in meters (default 5).
            Does not affect lake depths. Match this value in the downstream
            renderer when using river-specific styling.
        depth-scale:
            Scales the estimated maximum depth from shoreline slope and lake size
            before the cap is applied (default 0.3). Higher values deepen lakes.
        max-cells:
            Approximate upper limit on cells used to solve each lake basin
            (default 250000). Large lakes may use a coarser grid to stay within it.
        min-samples:
            Minimum shoreline-slope samples needed to trust a measured slope
            (default 16). Otherwise the fallback slope is used.
        default-slope:
            Fallback shoreline slope when measurements are unavailable or
            unreliable (default 0.02). Influences estimated maximum lake depth.
        skip-rivers:
            Exclude river polygons from the output. Use when rivers are provided
            by another layer. Default: false.
        overlap-policy:
            ``max-depth`` keeps the deeper value where water polygons overlap;
            ``error`` stops processing on overlaps. Default: ``max-depth``.
    
    Technical:
        Rasterizes each complete lake polygon and solves a Poisson field to
        derive a normalized depth shape. Depth is capped after an area- and
        slope-based estimate. The resulting basin is resampled to the reference
        DEM grid. Very small lakes can use constant-depth fallback values.
        Missing or untrusted slope records use ``default_slope``. Rivers are
        distinguished using the slope CSV status ``EXCLUDED_RIVER``.
    
        The selected solver grid is a lower bound on cell size, not a guaranteed
        output resolution. The raster output follows the reference DEM grid.
    
    Args:
        gpkg: Source GeoPackage containing water polygons.
        slope_csv: Shoreline-slope records keyed by polygon feature ID.
        reference_dem: Raster defining the output extent, grid, and CRS.
        output_tif: Destination synthetic-depth GeoTIFF.
        layer: GeoPackage layer containing water polygons.
        grid_m: Target basin computation cell size in ground meters.
        max_cells: Approximate maximum basin-solver cells per lake.
        depth_cap: Maximum synthetic lake depth in meters.
        river_depth: Constant river depth in meters.
        depth_scale: Multiplier for estimated maximum lake depth.
        basin_profile: Basin shape, either ``plateau`` or ``roundness``.
        basin_roundness: Power-curve shaping parameter for ``roundness``.
        plateau_ratio: Normalized threshold for the ``plateau`` floor.
        min_samples: Required slope observations for a measured estimate.
        default_slope: Fallback shoreline slope.
        overwrite: Whether to replace an existing output file.
        skip_rivers: Whether to omit river polygons.
        verbose: Whether to log per-feature diagnostics.
        progress: Whether to display a progress indicator.
        overlap_policy: Policy for overlapping polygons.
    
    Returns:
        list: Per-feature processing results and diagnostic status.
    
    Raises:
        ValueError: If inputs or configuration are invalid.
        RuntimeError: If the Poisson basin solver fails to converge.
        OSError: If inputs or output cannot be accessed."""
    for path in (gpkg, slope_csv, reference_dem):
        if not Path(path).is_file():
            raise ValueError(f"Missing input: {path}")
    if any(Path(output_tif).resolve() == Path(p).resolve() for p in (gpkg, slope_csv, reference_dem)):
        raise ValueError("Output must not overwrite any input")
    if Path(output_tif).exists() and not overwrite:
        raise ValueError(f"Output already exists: {output_tif} (use --overwrite)")
    if (not all(math.isfinite(v) and v > 0 for v in
                (grid_m, depth_cap, river_depth, depth_scale, basin_roundness, plateau_ratio))
            or max_cells < 100):
        raise ValueError("--grid-m, --depth-cap, --river-depth, --depth-scale, "
                         "--basin-roundness, and --plateau-ratio must be positive and finite; --max-cells >= 100")
    if plateau_ratio > 1.0:
        raise ValueError("--plateau-ratio must be between 0.0 and 1.0")
    if basin_profile not in ("plateau", "roundness"):
        raise ValueError("--basin-profile must be 'plateau' or 'roundness'")
    if overlap_policy not in ("error", "max-depth"):
        raise ValueError("--overlap-policy must be 'error' or 'max-depth'")
    if not math.isfinite(default_slope) or not 0 < default_slope < 20:
        raise ValueError("--default-slope must be finite and between 0 and 20")
    if min_samples < 0:
        raise ValueError("--min-samples must be nonnegative")

    slopes = load_slopes(slope_csv)
    report = []
    output_tif = Path(output_tif)
    output_tif.parent.mkdir(parents=True, exist_ok=True)
    temp_path = None
    try:
        with rasterio.open(reference_dem) as ref, fiona.open(gpkg, layer=layer) as src:
            if ref.crs is None or src.crs is None or not ref.crs.is_projected:
                raise ValueError("Reference raster needs a projected CRS, source needs a CRS")
            feature_count = len(src)
            if feature_count == 0:
                if slopes:
                    raise ValueError(
                        f"Water layer {layer!r} is empty, but shoreline slope CSV "
                        f"contains {len(slopes)} feature records")
                print(f"LakeSyntheticDepth: water layer {layer!r} has zero polygons; "
                      "creating a DEM-aligned NoData depth raster (normal empty input).", flush=True)
            transformer = Transformer.from_crs(src.crs, ref.crs, always_xy=True)
            profile = ref.profile.copy()
            profile.update(driver='GTiff', dtype='float32', count=1, nodata=NODATA,
                           compress='deflate', predictor=3, tiled=True,
                           blockxsize=256, blockysize=256, BIGTIFF='IF_SAFER')
            with tempfile.NamedTemporaryFile(dir=output_tif.parent, suffix='.tif', delete=False) as tmp:
                temp_path = Path(tmp.name)
            with rasterio.open(temp_path, 'w+', **profile) as dst:
                for _, block in dst.block_windows(1):
                    dst.write(np.full((int(block.height), int(block.width)), NODATA, dtype='float32'),
                              1, window=block)

                iterator = tqdm(src, total=feature_count, desc=f"Water ({basin_profile})", unit="polygon",
                                file=sys.stdout, disable=not progress,
                                dynamic_ncols=True, mininterval=0.2, leave=False)
                for feat in iterator:
                    fid = int(feat.id)
                    row = slopes.get(fid)
                    name = feat['properties'].get('name') or ''
                    status = row['status'] if row else ''
                    if status == 'EXCLUDED_RIVER' and skip_rivers:
                        report.append((fid, name, 'SKIP_RIVER', 'explicit --skip-rivers'))
                        continue

                    is_river = status == 'EXCLUDED_RIVER'
                    slope, slope_origin = select_slope(row, min_samples, default_slope)
                    try:
                        if not feat['geometry']:
                            raise ValueError('missing geometry')
                        geom = geometry_transform(transformer.transform, shape(feat['geometry']))
                        if geom.is_empty or not geom.is_valid or geom.area <= 0 or not math.isfinite(geom.area):
                            raise ValueError('empty, invalid, or zero-area geometry')
                        if geom.geom_type not in ('Polygon', 'MultiPolygon'):
                            raise ValueError(f'not polygonal: {geom.geom_type}')
                    except (ValueError, TypeError) as exc:
                        report.append((fid, name, 'SKIP_BAD_GEOMETRY', str(exc)))
                        if verbose:
                            tqdm.write(f"fid={fid} {name or '(unnamed)'} SKIP_BAD_GEOMETRY: {exc}", file=sys.stdout)
                        continue
                    bounds = geom.bounds
                    if (bounds[2] <= ref.bounds.left or bounds[0] >= ref.bounds.right or
                            bounds[3] <= ref.bounds.bottom or bounds[1] >= ref.bounds.top):
                        report.append((fid, name, 'SKIP_OUTSIDE_RASTER', ''))
                        continue
                    window = _feature_window(ref, geom)
                    if window is None:
                        report.append((fid, name, 'SKIP_OUTSIDE_RASTER', ''))
                        continue
                    target_transform = ref.window_transform(window)
                    shape_hw = (int(window.height), int(window.width))
                    native_mask = rasterize([(mapping(geom), 1)], out_shape=shape_hw,
                                            transform=target_transform, fill=0).astype(bool)
                    if not native_mask.any():
                        native_mask = rasterize([(mapping(geom), 1)], out_shape=shape_hw,
                                                transform=target_transform, fill=0,
                                                all_touched=True).astype(bool)
                    if not native_mask.any():
                        report.append((fid, name, 'SKIP_OUTSIDE_RASTER', 'no intersecting raster cells'))
                        continue

                    if is_river:
                        values = np.zeros(shape_hw, dtype='float32')
                        values[native_mask] = float(river_depth)
                        overlap_count = _write_water_patch(
                            dst, window, native_mask, values, fid=fid, overlap_policy=overlap_policy)
                        report.append((fid, name, 'OK_RIVER',
                                       f'{river_depth:.2f} m constant depth; overlap={overlap_count} px'))
                        if verbose:
                            tqdm.write(f"fid={fid:>4} {name or '(unnamed)':25} river_depth={river_depth:7.2f}m", file=sys.stdout)
                        continue

                    try:
                        basin, transform, effective_grid = basin_depth(
                            geom, slope, ref, grid_m=grid_m, max_cells=max_cells,
                            depth_cap=depth_cap, depth_scale=depth_scale,
                            basin_profile=basin_profile,
                            basin_roundness=basin_roundness,
                            plateau_ratio=plateau_ratio)
                    except ValueError as exc:
                        if str(exc).startswith("Lake too small for basin solver grid"):
                            center = geom.representative_point()
                            scale = physical_scale(ref, center.x, center.y)
                            flat_depth = lake_max_depth(geom, slope, scale,
                                                       depth_cap=depth_cap, depth_scale=depth_scale)
                            target = np.full(shape_hw, flat_depth, dtype='float32')
                            overlap_count = _write_water_patch(
                                dst, window, native_mask, target, fid=fid,
                                overlap_policy=overlap_policy)
                            report.append((fid, name, 'OK_FLAT_FALLBACK',
                                           f'depth={flat_depth:.2f}m; slope={slope:.5g} ({slope_origin}); overlap={overlap_count} px'))
                            continue
                        raise ValueError(f"fid={fid} name={name or '(unnamed)'!r}: {exc}") from exc
                    target = np.zeros(shape_hw, dtype='float32')
                    reproject(basin, target, src_transform=transform, src_crs=ref.crs,
                              dst_transform=target_transform, dst_crs=ref.crs,
                              src_nodata=None, dst_nodata=None,
                              resampling=Resampling.bilinear)
                    target = np.maximum(target, 0)
                    overlap_count = _write_water_patch(
                        dst, window, native_mask, target, fid=fid, overlap_policy=overlap_policy)
                    report.append((fid, name, 'OK',
                                   f'{float(basin.max()):.2f} m; solve grid {effective_grid:.1f} m; '
                                   f'overlap={overlap_count} px; slope={slope:.5g} ({slope_origin})'))
                    if verbose:
                        tqdm.write(f"fid={fid:>4} {name or '(unnamed)':25} max_depth={basin.max():7.2f}m  solver={effective_grid:5.1f}m", file=sys.stdout)

        os.replace(temp_path, output_tif)
        temp_path = None
        return report
    finally:
        if temp_path and temp_path.exists():
            temp_path.unlink()


def add_cli_arguments(p: argparse.ArgumentParser) -> None:
    """Register operation-specific command-line arguments."""
    p.add_argument('water_gpkg', type=Path)
    p.add_argument('lake_slopes_csv', type=Path)
    p.add_argument('reference_dem', type=Path)
    p.add_argument('output_depth_tif', type=Path)
    p.add_argument('--layer', default='water')
    p.add_argument('--grid-m', type=float, default=8,
                   help='Maximum desired basin solve cell size in ground meters (default: 8)')
    p.add_argument('--max-cells', type=int, default=250_000,
                   help='Maximum approximate basin solver grid cells')
    p.add_argument('--depth-cap', type=float, default=35,
                   help='Upper limit for lake synthetic depth in meters (default: 35)')
    p.add_argument('--depth-scale', type=float, default=0.3,
                   help='Scale factor for shoreline slope x area-derived radius (default: 0.3)')

    # Strategy Selector
    p.add_argument('--basin-profile', choices=('plateau', 'roundness'), default='plateau',
                   help="Basin floor algorithm: 'plateau' (flat sediment floor, default) "
                        "or 'roundness' (original power-curve profile)")

    # Parameters for each strategy
    p.add_argument('--plateau-ratio', type=float, default=0.55,
                   help="Threshold (0.0-1.0) where depth reaches 100%% max for '--basin-profile plateau' (default: 0.55)")
    p.add_argument('--basin-roundness', type=float, default=2.0,
                   help="Exponent for '--basin-profile roundness' (default: 2.0)")

    p.add_argument('--river-depth', type=float, default=5,
                   help='Constant synthetic depth for river polygons (default: 5)')
    p.add_argument('--skip-rivers', action='store_true',
                   help='Omit river polygons entirely. Use when rivers are rendered from a separate categorical layer.')
    p.add_argument('--min-samples', type=int, default=16,
                   help='Minimum samples for a measured slope; otherwise use fallback (default: 16)')
    p.add_argument('--default-slope', type=float, default=DEFAULT_SLOPE,
                   help='Fallback shoreline slope for untrusted/missing estimates (default: 0.02)')
    p.add_argument('--overwrite', action='store_true')
    p.add_argument('--overlap-policy', choices=('error', 'max-depth'), default='max-depth',
                   help='Handle overlapping water polygons: max-depth (default) combines using greater depth')
    p.add_argument('--no-progress', action='store_true',
                   help='Disable carriage-return progress reporting')


def execute_cli(args: argparse.Namespace) -> int | None:
    """Execute the operation with parsed arguments and return its original status."""
    from GeoVectorTools.cli_commands.errors import exit_with_message as _cli_exit
    try:
        report = lake_synthetic_depth(args.water_gpkg, args.lake_slopes_csv, args.reference_dem,
                                      args.output_depth_tif, layer=args.layer, grid_m=args.grid_m,
                                      max_cells=args.max_cells, depth_cap=args.depth_cap,
                                      river_depth=args.river_depth,
                                      depth_scale=args.depth_scale,
                                      basin_profile=args.basin_profile,
                                      basin_roundness=args.basin_roundness,
                                      plateau_ratio=args.plateau_ratio,
                                      min_samples=args.min_samples, default_slope=args.default_slope,
                                      overwrite=args.overwrite, skip_rivers=args.skip_rivers,
                                      verbose=args.verbose,
                                      progress=not args.no_progress,
                                      overlap_policy=args.overlap_policy)
    except (ValueError, RuntimeError, OSError) as exc:
        _cli_exit(1, f'ERROR: {exc}\n')
    from collections import Counter
    if not report:
        print(f"Created {args.output_depth_tif}: 0 polygons; NoData depth raster (header-only input)")
    else:
        print(f"Created {args.output_depth_tif}: {dict(Counter(r[2] for r in report))}")
