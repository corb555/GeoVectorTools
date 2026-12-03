"""CLI adapter for extract_features."""
from __future__ import annotations

import argparse

from geo_framework.cli import Command


class ExtractFeatures(Command):
    """Export a geographically bounded PostGIS category population to CSV.

    Run: python -m TileWorks.extract_features --config config/omt_peaks.yml      --bbox '-126,24.5,-102,50' --database 'host=localhost dbname=gis'      --output build/peaks_base_features.csv

    Requires PyYAML and psycopg 3 (pip install 'psycopg[binary]' PyYAML).
    View owns eligibility; profile owns exported columns; normalization is pure."""

    @staticmethod
    def add_arguments(parser: argparse.ArgumentParser) -> None:
        """Register the operation-specific arguments."""
        from GeoVectorTools.extract_features import add_cli_arguments

        add_cli_arguments(parser)

    def execute(self) -> None:
        """Execute the operation and propagate its original failure status."""
        from GeoVectorTools.extract_features import execute_cli

        status = execute_cli(self.args)
        if status not in (None, 0):
            raise SystemExit(status)
