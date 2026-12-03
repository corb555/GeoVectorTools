"""CLI adapter for osm_gpkg_reclassify."""
from __future__ import annotations

import argparse

from geo_framework.cli import Command


class OsmGpkgReclassify(Command):
    """Classify OSM GeoPackage polygons into ordered, named thematic layers.

    Each source feature is inspected once. The first matching class owns it;
    area rejection does not fall through to another class. Empty layers are valid.
    Original geometry and attributes are preserved; theme_value is added."""

    @staticmethod
    def add_arguments(parser: argparse.ArgumentParser) -> None:
        """Register the operation-specific arguments."""
        from GeoVectorTools.osm_gpkg_reclassify import add_cli_arguments

        add_cli_arguments(parser)

    def execute(self) -> None:
        """Execute the operation and propagate its original failure status."""
        from GeoVectorTools.osm_gpkg_reclassify import execute_cli

        status = execute_cli(self.args)
        if status not in (None, 0):
            raise SystemExit(status)
