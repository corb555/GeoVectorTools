"""CLI adapter for publish_osm."""
from __future__ import annotations

import argparse

from geo_framework.cli import Command


class PublishOsm(Command):
    """Publishes a classified OSM file to a PostGIS database using osm2pgsql.

    This script acts as a safe and robust wrapper around the `osm2pgsql` command-line
    tool. It is designed to be called from an automated build system."""

    @staticmethod
    def add_arguments(parser: argparse.ArgumentParser) -> None:
        """Register the operation-specific arguments."""
        from GeoVectorTools.publish_osm import add_cli_arguments

        add_cli_arguments(parser)

    def execute(self) -> None:
        """Execute the operation and propagate its original failure status."""
        from GeoVectorTools.publish_osm import execute_cli

        status = execute_cli(self.args)
        if status not in (None, 0):
            raise SystemExit(status)
