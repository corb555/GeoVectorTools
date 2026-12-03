"""CLI adapter for duplicate_score."""
from __future__ import annotations

import argparse

from geo_framework.cli import Command


class DuplicateScore(Command):
    """Create a per-category enrichment CSV counting repeated single-token names.

    The input is one ranking population (for example, USWest geology). Counts
    are case-insensitive, include the feature itself, and are calculated only
    across single-token names. Multiword and empty names are omitted from output.

    Example:
        geo-vector duplicate_score         --input build/uswest/interim/uswest_geology_base_features.csv         --id-column osm_id         --output data/external/uswest_geology_duplicate_score_enrich.csv         --verbose"""

    @staticmethod
    def add_arguments(parser: argparse.ArgumentParser) -> None:
        """Register the operation-specific arguments."""
        from GeoVectorTools.duplicate_score import add_cli_arguments

        add_cli_arguments(parser)

    def execute(self) -> None:
        """Execute the operation and propagate its original failure status."""
        from GeoVectorTools.duplicate_score import execute_cli

        status = execute_cli(self.args)
        if status not in (None, 0):
            raise SystemExit(status)
