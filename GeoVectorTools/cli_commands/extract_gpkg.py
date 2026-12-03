"""CLI adapter for extract_gpkg."""
from __future__ import annotations

import argparse

from geo_framework.cli import Command


class ExtractGpkg(Command):
    """Extract GeoPackage layers to the extent and CRS of a reference raster."""

    @staticmethod
    def add_arguments(parser: argparse.ArgumentParser) -> None:
        """Register the operation-specific arguments."""
        from GeoVectorTools.extract_gpkg import add_cli_arguments

        add_cli_arguments(parser)

    def execute(self) -> None:
        """Execute the operation and propagate its original failure status."""
        from GeoVectorTools.extract_gpkg import execute_cli

        status = execute_cli(self.args)
        if status not in (None, 0):
            raise SystemExit(status)
