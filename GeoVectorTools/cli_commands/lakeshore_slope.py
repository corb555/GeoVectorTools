"""CLI adapter for lakeshore_slope."""
from __future__ import annotations

import argparse

from geo_framework.cli import Command


class LakeshoreSlope(Command):
    """Estimate shoreline slope for each lake polygon in a GeoPackage and output in a CSV.

    Read water polygons from a GeoPackage and sample a DEM-aligned slope raster
    whose cell values are **degrees**. Sample points are taken
    outside each polygon, approximately normal to its exterior shoreline.

    Write a CSV keyed by each GeoPackage feature ID (``fid``).
    An empty input layer produces a header-only CSV. Existing CLI flags and CSV
    columns are retained, including legacy fields that no longer describe rings.
    Potential cleanup:

    Item    Cleanup
    ring_pixel_count        Rename to sample_positions_in_raster
    --outer-m       Remove
    --debug-gpkg    Remove
    --inner-m       Keep; it controls the landward offset"""

    @staticmethod
    def add_arguments(parser: argparse.ArgumentParser) -> None:
        """Register the operation-specific arguments."""
        from GeoVectorTools.lakeshore_slope import add_cli_arguments

        add_cli_arguments(parser)

    def execute(self) -> None:
        """Execute the operation and propagate its original failure status."""
        from GeoVectorTools.lakeshore_slope import execute_cli

        status = execute_cli(self.args)
        if status not in (None, 0):
            raise SystemExit(status)
