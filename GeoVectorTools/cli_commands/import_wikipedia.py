"""CLI adapter for import_wikipedia."""
from __future__ import annotations

import argparse

from geo_framework.cli import Command


class ImportWikipedia(Command):
    """One-time, offline migration of the schema-v2 Wikipedia JSON cache to SQLite.

    The JSON source is never modified. The requested destination must not exist.
    The database is published only after exhaustive round-trip and index verification.
    This is a migration tool, NOT a JSON compatibility layer for runtime consumers."""

    @staticmethod
    def add_arguments(parser: argparse.ArgumentParser) -> None:
        """Register the operation-specific arguments."""
        from GeoVectorTools.import_wikipedia_cache import add_cli_arguments

        add_cli_arguments(parser)

    def execute(self) -> None:
        """Execute the operation and propagate its original failure status."""
        from GeoVectorTools.import_wikipedia_cache import execute_cli

        status = execute_cli(self.args)
        if status not in (None, 0):
            raise SystemExit(status)
