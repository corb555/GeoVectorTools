"""CLI adapter for render_lake_depth."""
from __future__ import annotations

import argparse

from geo_framework.cli import Command


class RenderLakeDepth(Command):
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

    @staticmethod
    def add_arguments(parser: argparse.ArgumentParser) -> None:
        """Register the operation-specific arguments."""
        from GeoVectorTools.render_lake_depth import add_cli_arguments

        add_cli_arguments(parser)

    def execute(self) -> None:
        """Execute the operation and propagate its original failure status."""
        from GeoVectorTools.render_lake_depth import execute_cli

        status = execute_cli(self.args)
        if status not in (None, 0):
            raise SystemExit(status)
