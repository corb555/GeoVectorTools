"""CLI adapter for lake_synthetic_depth."""
from __future__ import annotations

import argparse

from geo_framework.cli import Command


class LakeSyntheticDepth(Command):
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

    @staticmethod
    def add_arguments(parser: argparse.ArgumentParser) -> None:
        """Register the operation-specific arguments."""
        from GeoVectorTools.lake_synthetic_depth import add_cli_arguments

        add_cli_arguments(parser)

    def execute(self) -> None:
        """Execute the operation and propagate its original failure status."""
        from GeoVectorTools.lake_synthetic_depth import execute_cli

        status = execute_cli(self.args)
        if status not in (None, 0):
            raise SystemExit(status)
