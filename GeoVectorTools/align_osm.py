"""Extract OSM data covering the geographic extent of a template DEM.

The DEM may use any Rasterio-supported CRS. Its bounds are transformed to an
EPSG:4326 longitude/latitude bounding box for ``osmium extract``. The result
is an OSM extract, not a geometrically clipped or raster-aligned dataset.
"""

from __future__ import annotations

import argparse
import logging
import math
from pathlib import Path
import shutil
import subprocess
from collections.abc import Sequence

import rasterio
from rasterio.crs import CRS
from rasterio.warp import transform_bounds

LOGGER = logging.getLogger(__name__)
GEOGRAPHIC_CRS = CRS.from_epsg(4326)
BOUNDARY_DENSIFICATION = 41
BBOX_DECIMALS = 8
OSMIUM_STRATEGY = "smart"


def template_bbox(dem_path: Path) -> tuple[float, float, float, float]:
    """Return the raster extent as a WGS84 longitude/latitude envelope.

    Args:
        dem_path: Raster used to determine the target geographic extent.

    Returns:
        Bounds as ``(west, south, east, north)`` in EPSG:4326.

    Raises:
        ValueError: If the raster lacks valid georeferencing or bounds.
        rasterio.errors.RasterioIOError: If the raster cannot be read.
    """
    with rasterio.open(dem_path) as dataset:
        if dataset.crs is None:
            raise ValueError(f"Template DEM has no CRS: '{dem_path}'")
        if dataset.width <= 0 or dataset.height <= 0:
            raise ValueError(f"Template DEM has invalid dimensions: '{dem_path}'")
        if dataset.crs.is_geographic and dataset.crs != GEOGRAPHIC_CRS:
            LOGGER.info("Transforming source geographic CRS %s to EPSG:4326", dataset.crs)
        if not all(math.isfinite(v) for v in dataset.bounds):
            raise ValueError(f"Template DEM contains non-finite bounds: '{dem_path}'")
        bounds = transform_bounds(
            dataset.crs,
            GEOGRAPHIC_CRS,
            *dataset.bounds,
            densify_pts=BOUNDARY_DENSIFICATION,
        )

    west, south, east, north = bounds
    if not all(map(math.isfinite, bounds)) or not (-180 <= west < east <= 180):
        raise ValueError(f"Template extent cannot be represented by one OSM longitude bbox: {bounds}")
    if not (-90 <= south < north <= 90):
        raise ValueError(f"Invalid template latitude bounds: {bounds}")
    return tuple(bounds)


def align_osm(
    source: Path,
    template: Path,
    output: Path,
    *,
    overwrite: bool = False,
) -> None:
    """Create an OSM extract around the template raster's geographic extent.

    Args:
        source: Input OSM PBF path.
        template: Georeferenced template DEM.
        output: Destination OSM PBF path.
        overwrite: Replace an existing destination only on successful extraction.

    Raises:
        FileNotFoundError: If a required input or Osmium binary is missing.
        FileExistsError: If output exists without overwrite enabled.
        ValueError: If paths or template geometry are invalid.
        RuntimeError: If the Osmium command fails.
    """
    for label, path in (("Source OSM", source), ("Template DEM", template)):
        if not path.is_file():
            raise FileNotFoundError(f"{label} file not found: '{path}'")
    if source.resolve() == output.resolve():
        raise ValueError("Source and output OSM paths must differ")
    if output.exists() and not overwrite:
        raise FileExistsError(f"Output already exists: '{output}'. Use --overwrite to replace it.")
    osmium = shutil.which("osmium")
    if osmium is None:
        raise FileNotFoundError("Cannot find 'osmium' on PATH; install osmium-tool before running align-osm")

    bounds = template_bbox(template)
    # Expand outward at decimal rounding boundaries to avoid inadvertently
    # excluding a narrow strip of the requested raster extent.
    unit = 10**BBOX_DECIMALS
    west, south = (math.floor(value * unit) / unit for value in bounds[:2])
    east, north = (math.ceil(value * unit) / unit for value in bounds[2:])
    bbox = ",".join(f"{value:.{BBOX_DECIMALS}f}" for value in (west, south, east, north))
    LOGGER.info("Template: %s", template)
    LOGGER.info("OSM extract bounds (EPSG:4326): %s", bbox)
    LOGGER.info("Strategy: %s", OSMIUM_STRATEGY)

    # Osmium writes to a temporary .osm.pbf file; no failed extraction can
    # destroy an existing successful output.
    import tempfile

    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=f".{output.stem}.", dir=output.parent) as directory:
        staged = Path(directory) / "extract.osm.pbf"
        command = [
            osmium, "extract", "--bbox", bbox, "--strategy", OSMIUM_STRATEGY,
            str(source), "-o", str(staged),
        ]
        try:
            subprocess.run(command, check=True)
        except subprocess.CalledProcessError as exc:
            raise RuntimeError(f"osmium extract failed with exit code {exc.returncode} for '{source}'") from exc
        if not staged.is_file() or staged.stat().st_size == 0:
            raise RuntimeError("osmium extract completed but did not produce a nonempty output PBF")
        # Check again to avoid replacing a file that appeared during processing.
        if output.exists() and not overwrite:
            raise FileExistsError(f"Output appeared during extraction: '{output}'")
        staged.replace(output)
    LOGGER.info("Created OSM extract: %s (%s bytes)", output, f"{output.stat().st_size:,}")


def add_cli_arguments(parser: argparse.ArgumentParser) -> None:
    """Register operation-specific command-line arguments."""
    parser.add_argument("source", type=Path, help="Source .osm.pbf file")
    parser.add_argument("template", type=Path, help="Template DEM GeoTIFF")
    parser.add_argument("output", type=Path, help="Output .osm.pbf file")
    parser.add_argument("--overwrite", action="store_true", help="Replace an existing output after success")


def execute_cli(args: argparse.Namespace) -> int | None:
    """Execute the operation with parsed arguments and return its original status."""
    try:
        align_osm(args.source, args.template, args.output, overwrite=args.overwrite)
    except (OSError, ValueError, RuntimeError, rasterio.errors.RasterioError) as exc:
        LOGGER.error("align-osm: %s", exc)
        return 1
    return 0
