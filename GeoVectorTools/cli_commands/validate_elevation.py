"""CLI adapter for validate_elevation."""
from __future__ import annotations

import argparse

from geo_framework.cli import Command


class ValidateElevation(Command):
    """Validate PostGIS OSM peak elevations against a DEM, with resumable batch commits.

    The OSM peaks view reads tags -> 'ele', so corrections update that hstore key.
    The first observed original is retained in planet_osm_point.osm_ele (if NULL).
    Run after OSM import and before publication/extraction."""

    @staticmethod
    def add_arguments(parser: argparse.ArgumentParser) -> None:
        """Register the operation-specific arguments."""
        from GeoVectorTools.validate_elevation import add_cli_arguments

        add_cli_arguments(parser)

    def execute(self) -> None:
        """Execute the operation and propagate its original failure status."""
        from GeoVectorTools.validate_elevation import execute_cli

        status = execute_cli(self.args)
        if status not in (None, 0):
            raise SystemExit(status)
