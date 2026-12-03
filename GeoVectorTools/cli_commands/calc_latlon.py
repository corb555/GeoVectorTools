"""CLI adapter for calc_latlon."""
from __future__ import annotations

import argparse

from geo_framework.cli import Command


class CalcLatlon(Command):
    """calc_latlon.py

    This script reads an OpenStreetMap (OSM) file, extracts polygon AND linestring features
    to geojson, calculates their area/length and centroid (latitude/longitude), and
    exports the results to a CSV file."""

    @staticmethod
    def add_arguments(parser: argparse.ArgumentParser) -> None:
        """Register the operation-specific arguments."""
        from GeoVectorTools.calc_latlon import add_cli_arguments

        add_cli_arguments(parser)

    def execute(self) -> None:
        """Execute the operation and propagate its original failure status."""
        from GeoVectorTools.calc_latlon import execute_cli

        status = execute_cli(self.args)
        if status not in (None, 0):
            raise SystemExit(status)
