"""CLI adapter for gpkg_calc."""
from __future__ import annotations

import argparse

from geo_framework.cli import Command


class GpkgCalc(Command):
    """Calculate a named derived column in a GeoPackage layer.

    Example:
        geo-vector gpkg_calc input.gpkg output.gpkg         --layer rivers         --column weight         --calc catchment_strahler

    The input GeoPackage is copied to the output first, then only the requested
    layer is modified. Other layers, indexes, metadata, and attributes are preserved.

    GeoPackage writes are performed through GDAL/OGR rather than Python's raw
    ``sqlite3`` connection. A spatially indexed GeoPackage may contain triggers
    that call GeoPackage spatial functions such as ``ST_IsEmpty``; those functions
    are registered by the GDAL GeoPackage driver but are not available in a plain
    Python SQLite connection.

    Calculators:
    - catchment_strahler - Cartographic river weight from catchment area and Strahler order"""

    @staticmethod
    def add_arguments(parser: argparse.ArgumentParser) -> None:
        """Register the operation-specific arguments."""
        from GeoVectorTools.gpkg_calc import add_cli_arguments

        add_cli_arguments(parser)

    def execute(self) -> None:
        """Execute the operation and propagate its original failure status."""
        from GeoVectorTools.gpkg_calc import execute_cli

        status = execute_cli(self.args)
        if status not in (None, 0):
            raise SystemExit(status)
