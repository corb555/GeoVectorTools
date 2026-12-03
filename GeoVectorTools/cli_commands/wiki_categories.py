"""CLI adapter for wiki_categories."""
from __future__ import annotations

import argparse

from geo_framework.cli import Command


class WikiCategories(Command):
    """Build and incrementally update a local Wikidata category cache.

    The utility scans the Wikidata entity section of the shared Wiki metadata cache
    for P31 ("instance of") QIDs, fetches each class's human-readable label and direct
    P279 ("subclass of") parents, then recursively resolves those parents until the
    discovered class graph is complete.

    Cache format:

    {
      "p31": {
        "Q12345": {
          "label": "stratovolcano",
          "subclass_of": ["Q8072"]
        }
      }
    }

    DATA INTEGRITY:
    Required API fields must raise if missing. Do not hide schema errors with
    dict.get(..., default), swallowed exceptions, or fabricated values.
    Optional missing data may use None/empty collections only when absence is a
    documented domain state."""

    @staticmethod
    def add_arguments(parser: argparse.ArgumentParser) -> None:
        """Register the operation-specific arguments."""
        from GeoVectorTools.wiki_categories import add_cli_arguments

        add_cli_arguments(parser)

    def execute(self) -> None:
        """Execute the operation and propagate its original failure status."""
        from GeoVectorTools.wiki_categories import execute_cli

        status = execute_cli(self.args)
        if status not in (None, 0):
            raise SystemExit(status)
