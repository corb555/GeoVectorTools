"""CLI adapter for river_rasterize."""
from __future__ import annotations

import argparse

from geo_framework.cli import Command


class RiverRasterize(Command):
    """Rasterize weighted river centerlines onto the exact grid of a reference raster.

    Each river reach is assigned a geographic width by linearly scaling a numeric
    weight field, buffered by half that width, and rasterized as a binary mask.

    The output exactly matches the reference raster's CRS, transform, extent, width,
    and height. River pixels are 1 by default. Unused pixels are explicitly written
    as 0, and 0 is also the default NoData value.

    Example:

        river_rasterize.py         data/shapefiles/hydroshed/uswest_rivers.gpkg         build/Sedona/interim/Sedona_EVT_classes.tif         build/Sedona/interim/Sedona_river_mask.tif         --min-weight 20         --min-width-m 10         --max-width-m 250         --exclude-mask data/shapefiles/hydroshed/dry_basins.gpkg

    Default weight mapping:

        weight 0.05 -> --min-width-m
        weight 600  -> --max-width-m

    Widths are in metres, not pixels. The reference raster must therefore use a
    projected CRS with metre units, such as EPSG:3857.

    One or more ``--exclude-mask`` vector files may be supplied. Their polygon
    geometries are unioned and removed from buffered river geometry before
    rasterization, so excluded areas remain background/NoData."""

    @staticmethod
    def add_arguments(parser: argparse.ArgumentParser) -> None:
        """Register the operation-specific arguments."""
        from GeoVectorTools.river_rasterize import add_cli_arguments

        add_cli_arguments(parser)

    def execute(self) -> None:
        """Execute the operation and propagate its original failure status."""
        from GeoVectorTools.river_rasterize import execute_cli

        status = execute_cli(self.args)
        if status not in (None, 0):
            raise SystemExit(status)
