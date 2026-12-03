"""CLI adapter for align_osm."""
from __future__ import annotations

import argparse

from geo_framework.cli import Command


class AlignOsm(Command):
    """Extract OSM data covering the geographic extent of a template DEM.

    The DEM may use any Rasterio-supported CRS. Its bounds are transformed to an
    EPSG:4326 longitude/latitude bounding box for ``osmium extract``. The result
    is an OSM extract, not a geometrically clipped or raster-aligned dataset."""

    @staticmethod
    def add_arguments(parser: argparse.ArgumentParser) -> None:
        """Register the operation-specific arguments."""
        from GeoVectorTools.align_osm import add_cli_arguments

        add_cli_arguments(parser)

    def execute(self) -> None:
        """Execute the operation and propagate its original failure status."""
        from GeoVectorTools.align_osm import execute_cli

        status = execute_cli(self.args)
        if status not in (None, 0):
            raise SystemExit(status)
