"""CLI adapter for match_wikipedia."""
from __future__ import annotations

import argparse

from geo_framework.cli import Command


class MatchWikipedia(Command):
    """Validate cached Wikipedia/Wikidata lookups and build trusted output.

    This utility performs no HTTP requests and never modifies either cache.

    Inputs:
        - Feature CSV.
        - Wikipedia/Wikidata metadata cache.
        - wiki_categories.json containing P31 labels and recursive P279 parents.
        - Category-specific validation YAML.

    Outputs:
        - *_wikipedia_enrich.csv: ACCEPT rows only; safe for unconditional
          downstream use.
        - *_wikipedia_diagnostics.csv: Every attempted row with full
          validation context.
        - *_wikipedia_validated.tsv: ACCEPT rows with the full resolved
          Wikipedia record plus OSM/validation provenance; includes
          normalized summary plus summary_descriptive with item-name
          and common placename boilerplate removed for text analysis.
    """

    @staticmethod
    def add_arguments(parser: argparse.ArgumentParser) -> None:
        """Register the operation-specific arguments."""
        from GeoVectorTools.match_wikipedia import add_cli_arguments

        add_cli_arguments(parser)

    def execute(self) -> None:
        """Execute the operation and propagate its original failure status."""
        from GeoVectorTools.match_wikipedia import execute_cli

        status = execute_cli(self.args)
        if status not in (None, 0):
            raise SystemExit(status)
