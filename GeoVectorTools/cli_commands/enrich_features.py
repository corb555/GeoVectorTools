"""CLI adapter for enrich_features."""
from __future__ import annotations

import argparse

from geo_framework.cli import Command


class EnrichFeatures(Command):
    """Merge named enrichment CSVs into a base CSV.

    Use ``--input`` for the base CSV, ``--config`` for YAML merge rules, and
    repeated ``--enrichment NAME=FILE`` arguments for available enrichment CSVs.
    The configuration selects which named files to merge, which columns to use,
    and their ``safe``/``overwrite`` update modes. Unselected files are ignored
    without being opened or validated; CLI argument order and filenames do not
    select merge behavior. The standalone merge configuration needs only
    ``id_column`` and a nonempty ``enrichment`` mapping. It must not contain
    upstream extraction settings; extraction and merging have separate inputs.

    All joins use the configured ID and preserve base rows. Missing selected files,
    malformed selected CSVs, duplicate enrichment IDs, and missing columns are errors.
    Header-only CSVs are valid; output is written atomically after successful merges.
    The utility is independent of the caller and of the CSVs' subject matter."""

    @staticmethod
    def add_arguments(parser: argparse.ArgumentParser) -> None:
        """Register the operation-specific arguments."""
        from GeoVectorTools.enrich_features import add_cli_arguments

        add_cli_arguments(parser)

    def execute(self) -> None:
        """Execute the operation and propagate its original failure status."""
        from GeoVectorTools.enrich_features import execute_cli

        status = execute_cli(self.args)
        if status not in (None, 0):
            raise SystemExit(status)
