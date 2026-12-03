"""CLI adapter for extract_osm."""
from __future__ import annotations

import argparse

from geo_framework.cli import Command


class ExtractOsm(Command):
    """Executable script for  Pure OSM feature extraction.

    This script handles command-line argument parsing and orchestrates the osm extraction
    process by configuring and running the ExtractOsm class. It reads an OSM file
    and produces a base features CSV without any external data enrichment."""

    @staticmethod
    def add_arguments(parser: argparse.ArgumentParser) -> None:
        """Register the operation-specific arguments."""
        from GeoVectorTools.run_extract_osm import add_cli_arguments

        add_cli_arguments(parser)

    def execute(self) -> None:
        """Execute the operation and propagate its original failure status."""
        from GeoVectorTools.run_extract_osm import execute_cli

        status = execute_cli(self.args)
        if status not in (None, 0):
            raise SystemExit(status)
