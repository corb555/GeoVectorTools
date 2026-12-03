"""CLI adapter for spatial_match."""
from __future__ import annotations

import argparse

from geo_framework.cli import Command


class SpatialMatch(Command):
    """Command-line entry point for generic spatial matching.
    Given two lists of points, match the external points to feature points using a spatial join
    and fuzzy text matching."""

    @staticmethod
    def add_arguments(parser: argparse.ArgumentParser) -> None:
        """Register the operation-specific arguments."""
        from GeoVectorTools.spatial_matcher.spatial_match import add_cli_arguments

        add_cli_arguments(parser)

    def execute(self) -> None:
        """Execute the operation and propagate its original failure status."""
        from GeoVectorTools.spatial_matcher.spatial_match import execute_cli

        status = execute_cli(self.args)
        if status not in (None, 0):
            raise SystemExit(status)
