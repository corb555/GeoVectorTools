"""CLI adapter for cache_wikipedia."""
from __future__ import annotations

import argparse

from geo_framework.cli import Command


class CacheWikipedia(Command):
    """Fetch raw Wikipedia/Wikidata metadata for OSM feature names.

    This utility is acquisition-only. It updates a shared local JSON cache with raw
    Wikipedia/Wikidata facts matching the name. A separate process is used to
    validate whether the Wikipedia data is for the desired entity.

    {
        "schema_version": 2,
        "wikipedia": {
            "lang:Requested Title": {
                "resolved_title": str,
                "wikipedia_length": int | None,
                "wikipedia_links": int | None,
                "summary": str,
                "disambiguation": bool,
                "disambiguation_links": list[str],
                "wikipedia_lat": float | None,
                "wikipedia_lon": float | None,
                "wikidata_id": str | None,
                "missing": bool
            }
        },
        "wikidata": {
            "Q123": {
                "instance_of": list[str],
                "wikidata_sitelink_count": int,
                "enwiki_title": str | None,
                "wikidata_lat": float | None,
                "wikidata_lon": float | None
            }
        }
    }

    Wikipedia cache identity remains the normalized title requested by this pipeline:
        "lang:Requested Title"

    Wikidata cache identity is the QID itself.

    DATA INTEGRITY:
    Required API fields raise if missing. Do not hide schema/programming errors with
    fabricated defaults. Optional API fields use explicit documented absence states.
    Unknown numeric data is represented by None, never by 0."""

    @staticmethod
    def add_arguments(parser: argparse.ArgumentParser) -> None:
        """Register the operation-specific arguments."""
        from GeoVectorTools.cache_wikipedia import add_cli_arguments

        add_cli_arguments(parser)

    def execute(self) -> None:
        """Execute the operation and propagate its original failure status."""
        from GeoVectorTools.cache_wikipedia import execute_cli

        status = execute_cli(self.args)
        if status not in (None, 0):
            raise SystemExit(status)
