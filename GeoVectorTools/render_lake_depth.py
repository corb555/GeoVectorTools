#!/usr/bin/env python3
"""Render synthetic lake depths as shaded, transparent water colors.

Turn a synthetic bathymetry raster into an RGBA map layer. Configure the
shallow and deep colors, their transition through the water column, and
opacity to create subtle or dramatic lake-depth effects. Optional shoreline
feathering softens lake edges; separate river styling keeps narrow waterways
legible at map scale.

This is cartographic styling of synthetic depth, not measured bathymetry.
The input depth raster can be reused with different colors and settings
without regenerating the underlying lake basins.

Technical:
    Depth maps to an RGB/alpha gradient using a power curve. NoData and
    non-water pixels are transparent. The output is a georeferenced RGBA
    GeoTIFF processed in blocks."""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import numpy as np
import rasterio
from rasterio.enums import ColorInterp
from rasterio.windows import Window
from scipy.ndimage import distance_transform_edt
from tqdm import tqdm


def parse_rgb(value: str) -> tuple[int, int, int]:
    """Parse a cartographic RGB color from hex or comma-separated values.
    
    Technical:
        Accepts ``#RRGGBB`` or three integers from 0 to 255."""
    value = value.strip()
    if value.startswith('#'):
        if len(value) != 7:
            raise argparse.ArgumentTypeError('Expected #RRGGBB')
        try:
            return tuple(bytes.fromhex(value[1:]))
        except ValueError as exc:
            raise argparse.ArgumentTypeError('Invalid hex RGB color') from exc
    try:
        channels = tuple(int(part.strip()) for part in value.split(','))
    except ValueError as exc:
        raise argparse.ArgumentTypeError('Expected R,G,B or #RRGGBB') from exc
    if len(channels) != 3 or any(channel < 0 or channel > 255 for channel in channels):
        raise argparse.ArgumentTypeError('RGB requires three integers from 0 to 255')
    return channels


def parse_alpha(value: str) -> int:
    """Parse an opacity value between 0 and 255.
    
    Technical:
        Zero is transparent; 255 is opaque."""
    try:
        alpha = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError('Alpha must be an integer from 0 to 255') from exc
    if not 0 <= alpha <= 255:
        raise argparse.ArgumentTypeError('Alpha must be an integer from 0 to 255')
    return alpha


def map_depth_to_gradient(values: np.ndarray, valid: np.ndarray, deep_at: float,
                          gamma: float) -> np.ndarray:
    """Map water depth to a nonlinear shallow-to-deep color position.
    
    A gamma greater than one favors the shallow color across more of the lake;
    a gamma below one makes the deep color appear sooner.
    
    Technical:
        Clamps depth divided by ``deep_at`` to 0–1 and raises it to ``gamma``."""
    base = np.clip(np.where(valid, values, 0.0) / deep_at, 0.0, 1.0)
    return np.power(base, gamma, where=np.ones_like(base, dtype=bool))


def colorize(depth: np.ma.MaskedArray, rgb_0m: tuple[int, int, int],
             rgb_deep: tuple[int, int, int], deep_at: float,
             gamma: float, alpha_0m: int = 150, alpha_deep: int = 255,
             edge_factor: np.ndarray | None = None) -> np.ndarray:
    """Convert depth values to a transparent, colorized water raster.
    
    Technical:
        Produces a uint8 RGBA array arranged as four bands, preserving
        transparency outside valid water cells."""
    values = np.asarray(depth.data, dtype=np.float32)
    valid = (~np.ma.getmaskarray(depth)) & np.isfinite(values) & (values >= 0)
    t = map_depth_to_gradient(values, valid, deep_at, gamma)
    shallow = np.asarray(rgb_0m, dtype=np.float32)[:, None, None]
    deep = np.asarray(rgb_deep, dtype=np.float32)[:, None, None]
    result = np.empty((4, *values.shape), dtype=np.uint8)
    result[:3] = np.rint(shallow * (1.0 - t) + deep * t).astype(np.uint8)
    alpha = np.rint(alpha_0m * (1.0 - t) + alpha_deep * t)
    if edge_factor is not None:
        if edge_factor.shape != values.shape:
            raise ValueError('Edge factor shape must match depth window')
        alpha = alpha * edge_factor
    result[3] = np.where(valid, np.rint(alpha), 0).astype(np.uint8)
    return result



def shoreline_edge_factor(src: rasterio.io.DatasetReader, window: Window,
                          ramp_px: float) -> np.ndarray:
    """Soften water opacity gradually inward from the shoreline.
    
    Technical:
        Samples a halo around each processing window so distance-based
        feathering stays seamless across block boundaries. Raster outer edges
        are not treated as shorelines."""
    halo = math.ceil(ramp_px) + 2
    col0 = max(0, int(window.col_off) - halo)
    row0 = max(0, int(window.row_off) - halo)
    col1 = min(src.width, int(window.col_off + window.width) + halo)
    row1 = min(src.height, int(window.row_off + window.height) + halo)
    expanded = Window(col0, row0, col1 - col0, row1 - row0)
    depth = src.read(1, window=expanded, masked=True)
    values = np.asarray(depth.data)
    wet = (~np.ma.getmaskarray(depth)) & np.isfinite(values) & (values >= 0)

    # Avoid treating the DEM's rectangular outer extent as a shoreline.
    padding = ((halo if row0 == 0 else 0, halo if row1 == src.height else 0),
               (halo if col0 == 0 else 0, halo if col1 == src.width else 0))
    padded_wet = np.pad(wet, padding, mode='constant', constant_values=True)
    if padded_wet.all():
        return np.ones((int(window.height), int(window.width)), dtype=np.float32)
    distance = distance_transform_edt(padded_wet)
    r0 = int(window.row_off) - row0 + padding[0][0]
    c0 = int(window.col_off) - col0 + padding[1][0]
    core = distance[r0:r0 + int(window.height), c0:c0 + int(window.width)]
    return np.clip((core - 1.0) / ramp_px, 0.0, 1.0).astype(np.float32)


def render_rivers(src: rasterio.io.DatasetReader, window: Window,
                  rgba: np.ndarray, *, river_depth: float, width_px: float,
                  river_alpha: int, river_rgb: tuple[int, int, int]) -> None:
    """Make narrow river polygons more visible in the water overlay.
    
    Optionally widen the river footprint and apply its own color and opacity,
    without recoloring existing non-river lake water.
    
    Technical:
        Identifies rivers by exact constant synthetic depth and applies an
        antialiased outward dilation using padded raster reads."""
    halo = math.ceil(width_px) + 2
    col0 = max(0, int(window.col_off) - halo)
    row0 = max(0, int(window.row_off) - halo)
    col1 = min(src.width, int(window.col_off + window.width) + halo)
    row1 = min(src.height, int(window.row_off + window.height) + halo)
    expanded = Window(col0, row0, col1 - col0, row1 - row0)
    depth = src.read(1, window=expanded, masked=True)
    data = np.asarray(depth.data)
    wet = (~np.ma.getmaskarray(depth)) & np.isfinite(data) & (data >= 0)
    river = wet & (data == river_depth)
    if not river.any():
        return

    r0 = int(window.row_off) - row0
    c0 = int(window.col_off) - col0
    h, w = int(window.height), int(window.width)
    core_river = river[r0:r0+h, c0:c0+w]
    core_wet = wet[r0:r0+h, c0:c0+w]
    if width_px > 0:
        distances = distance_transform_edt(~river)[r0:r0+h, c0:c0+w]
        # At width 1, neighboring cell centers are just inside the 1-pixel
        # expansion. Use a half-pixel transition to avoid blocky additions.
        coverage = np.clip(width_px + 0.5 - distances, 0, 1)
    else:
        coverage = core_river.astype(np.float32)
    coverage = np.where(core_river, 1.0, np.where(core_wet, 0.0, coverage))
    affected = coverage > 0
    if not affected.any():
        return
    for band, channel in enumerate(river_rgb):
        rgba[band, affected] = channel
    added_alpha = np.rint(river_alpha * coverage).astype(np.uint8)
    rgba[3, affected] = np.maximum(rgba[3, affected], added_alpha[affected])


def render(input_path: Path, output_path: Path, rgb_0m: tuple[int, int, int],
           rgb_deep: tuple[int, int, int], deep_at: float, gamma: float,
           alpha_0m: int = 150, alpha_deep: int = 255,
           progress: bool = True, edge_ramp_px: float = 0.0,
           river_width_px: float = 0.0, river_alpha: int = 235,
           river_rgb: tuple[int, int, int] = (38, 51, 59),
           river_depth: float = 5.0) -> None:
    """Colorize a synthetic depth raster for use as a water overlay.
    
    Use shallow and deep colors to establish a consistent water palette, then
    adjust the depth transition and transparency to keep lake interiors from
    looking unnaturally dark. The ``gamma`` curve controls how quickly water
    moves toward the deep color. Shoreline feathering can soften hard raster
    edges, while optional river styling improves the visibility of narrow rivers.
    
    The result is an RGBA GeoTIFF suitable for compositing over the terrain map.
    All depths at or beyond ``deep-at`` receive the deep color and opacity.
    
    Configuration:
        rgb-0m:
            Water color at zero depth, as ``#RRGGBB`` or ``R,G,B``.
            Choose a color that blends naturally with the surrounding map.
        rgb-deep:
            Color reached at ``deep-at`` meters. A subtly darker shade often
            suggests depth without making lake interiors appear like dark holes.
        deep-at:
            Depth in meters where the deep color and opacity are reached
            (default 30). Shallower thresholds make more of the lake appear deep.
        gamma:
            Depth-to-color curve (default 2.8). Values above 1 keep more water
            near the shallow color; values below 1 darken more quickly.
        alpha-0m:
            Water opacity at zero depth, from 0 (transparent) to 255 (opaque).
            Lower values reveal more underlying terrain near shore. Default 150.
        alpha-deep:
            Opacity at ``deep-at`` meters, from 0 to 255 (default 255).
            Higher values make deep water more solid and less transparent.
        edge-ramp-px:
            Width of inward shoreline opacity feathering, in output pixels
            (default 0, disabled). Larger values produce a softer shoreline.
        river-width-px:
            Outward river widening, in pixels (default 0, disabled).
            Use a small positive value to keep narrow rivers visible.
        river-alpha:
            River opacity, 0–255 (default 235). Applies only when river widening
            is enabled; higher values make the river overlay more prominent.
        river-rgb:
            River color, as ``#RRGGBB`` or ``R,G,B``. Applies only when river
            widening is enabled; match or complement the lake palette.
        river-depth:
            Exact synthetic depth used to recognize river pixels (default 5 m).
            Must match the lake-depth generator's ``river-depth`` setting.
    
    Technical:
        Computes normalized depth ``min(depth / deep_at, 1) ** gamma`` for
        channel-by-channel RGB and alpha interpolation. Shoreline feathering
        uses a distance transform with block halos. River identification uses
        exact equality against the configured constant depth, not a separate
        river mask; non-river water is protected from river widening.
    
    Args:
        input_path: Synthetic depth GeoTIFF to render.
        output_path: Destination RGBA GeoTIFF.
        rgb_0m: RGB color at zero depth.
        rgb_deep: RGB color at ``deep_at``.
        deep_at: Depth threshold for the deep color in meters.
        gamma: Positive interpolation exponent.
        alpha_0m: Opacity at zero depth.
        alpha_deep: Opacity at ``deep_at``.
        progress: Whether to display block progress.
        edge_ramp_px: Shoreline feather width in pixels.
        river_width_px: Outward river widening in pixels.
        river_alpha: River overlay opacity.
        river_rgb: River overlay color.
        river_depth: Exact depth used to identify river pixels.
    
    Returns:
        None: Writes an RGBA GeoTIFF.
    
    Raises:
        ValueError: If inputs or configuration are invalid.
        OSError: If raster files cannot be accessed."""
    if not input_path.is_file():
        raise ValueError(f'Depth raster not found: {input_path}')
    if input_path.resolve() == output_path.resolve():
        raise ValueError('Output must not overwrite input depth raster')
    if deep_at <= 0:
        raise ValueError('--deep-at must be > 0')
    if gamma <= 0:
        raise ValueError('--gamma must be > 0')
    if not math.isfinite(edge_ramp_px) or edge_ramp_px < 0:
        raise ValueError('--edge-ramp-px must be finite and >= 0')
    if not (0 <= alpha_0m <= 255 and 0 <= alpha_deep <= 255):
        raise ValueError('--alpha-0m and --alpha-deep must be integers from 0 to 255')
    if not math.isfinite(river_width_px) or river_width_px < 0:
        raise ValueError('--river-width-px must be finite and >= 0')
    if not 0 <= river_alpha <= 255:
        raise ValueError('--river-alpha must be an integer from 0 to 255')
    if not math.isfinite(river_depth) or river_depth < 0:
        raise ValueError('--river-depth must be finite and >= 0')
    with rasterio.open(input_path) as src:
        if src.count != 1:
            raise ValueError(f'Expected one depth band, found {src.count}')
        output_path.parent.mkdir(parents=True, exist_ok=True)
        profile = src.profile.copy()
        profile.update(driver='GTiff', count=4, dtype='uint8', nodata=None,
                       photometric='RGB', compress='deflate', predictor=2,
                       tiled=True, blockxsize=256, blockysize=256)
        with rasterio.open(output_path, 'w', **profile) as dst:
            dst.colorinterp = (ColorInterp.red, ColorInterp.green,
                               ColorInterp.blue, ColorInterp.alpha)
            block_height, block_width = src.block_shapes[0]
            total_blocks = (math.ceil(src.height / block_height) *
                            math.ceil(src.width / block_width))
            with tqdm(src.block_windows(1), total=total_blocks,
                      desc='Render lake depth', unit='block', file=sys.stdout,
                      disable=not progress, mininterval=0.2, leave=True) as windows:
                for _, window in windows:
                    depth = src.read(1, window=window, masked=True)
                    edge_factor = (shoreline_edge_factor(src, window, edge_ramp_px)
                                   if edge_ramp_px > 0 else None)
                    rgba = colorize(depth, rgb_0m, rgb_deep, deep_at, gamma,
                                    alpha_0m, alpha_deep, edge_factor)
                    if river_width_px > 0:
                        render_rivers(src, window, rgba, river_depth=river_depth,
                                      width_px=river_width_px, river_alpha=river_alpha,
                                      river_rgb=river_rgb)
                    dst.write(rgba, window=window)


def add_cli_arguments(parser: argparse.ArgumentParser) -> None:
    """Register operation-specific command-line arguments."""
    parser.add_argument('depth_tif', type=Path)
    parser.add_argument('output_tif', type=Path)
    parser.add_argument('--rgb-0m', type=parse_rgb, default=(51, 65, 89),
                    help='Shallow RGB,')
    parser.add_argument('--rgb-deep', type=parse_rgb, default=(39, 51, 71),
                    help='Deep RGB at --deep-at, ')
    parser.add_argument('--alpha-0m', type=parse_alpha, default=150,
                        help='Alpha at 0 m, 0-255 (default: 150)')
    parser.add_argument('--alpha-deep', type=parse_alpha, default=255,
                        help='Alpha at --deep-at, 0-255 (default: 255)')
    parser.add_argument('--deep-at', type=float, default=30.0,
                        help='Depth in meters that maps to the deep color (default: 30)')
    parser.add_argument('--gamma', type=float, default=2.8,
                        help='Power-curve exponent for the gradient (default: 2.8)')
    parser.add_argument('--edge-ramp-px', type=float, default=0.0,
                        help='Feather water alpha inward from shore over N pixels (default: 0, disabled)')
    parser.add_argument('--river-width-px', type=float, default=0.0,
                        help='Widen constant-depth rivers outward by N pixels (default: 0, disabled)')
    parser.add_argument('--river-alpha', type=parse_alpha, default=235,
                        help='River opacity, ignoring shoreline edge feather (default: 235)')
    parser.add_argument('--river-rgb', type=parse_rgb, default=(38, 51, 59),
                        help='River color (default: #26333B)')
    parser.add_argument('--river-depth', type=float, default=5.0,
                        help='Exact constant depth used to identify rivers (default: 5 m)')
    parser.add_argument('--no-progress', action='store_true',
                        help='Disable tqdm progress output')


def execute_cli(args: argparse.Namespace) -> int | None:
    """Execute the operation with parsed arguments and return its original status."""
    from GeoVectorTools.cli_commands.errors import exit_with_message as _cli_exit
    try:
        render(args.depth_tif, args.output_tif, args.rgb_0m, args.rgb_deep,
               args.deep_at, args.gamma, args.alpha_0m, args.alpha_deep,
               progress=not args.no_progress, edge_ramp_px=args.edge_ramp_px,
               river_width_px=args.river_width_px, river_alpha=args.river_alpha,
               river_rgb=args.river_rgb, river_depth=args.river_depth)
    except (ValueError, OSError, rasterio.errors.RasterioError) as exc:
        _cli_exit(1, f'ERROR: {exc}\n')
    print(f'Created {args.output_tif}')
    return 0
