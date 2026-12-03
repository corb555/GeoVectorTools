"""CLI adapter for osm_to_gpkg."""
from __future__ import annotations

import argparse

from geo_framework.cli import Command


class OsmToGpkg(Command):
    """Extract OSM features into one or more validated GeoPackage layers.

    OSM selection uses repeatable ``--include`` and ``--exclude`` expressions from
    ``osmium tags-filter``. Polygon-area filtering can exempt features matching
    explicit ``--area-exempt-tag KEY=VALUE`` arguments. Exemptions are OR matches.

    Examples:
        High-resolution water extraction::

            geo-vector osm_to_gpkg input.osm.pbf water.gpkg             --layer multipolygons --name water --t-srs EPSG:3857             --include a/natural=water --include a/waterway=riverbank             --include a/landuse=reservoir             --exclude a/intermittent=yes --exclude 'a/seasonal!=no'             --min-area-m2 20000             --area-exempt-tag waterway=riverbank             --area-exempt-tag water=river

        Low-resolution profile: bypass OSM extraction while producing the same
        downstream layer contract (a valid empty GeoPackage)::

            geo-vector osm_to_gpkg input.osm.pbf water.gpkg             --name water --t-srs EPSG:3857 --empty-layer MultiPolygon

        ``--empty-layer`` does not read the input OSM path or invoke Osmium/OGR.
        It writes a valid GeoPackage containing zero features of the requested
        geometry type and CRS; the existing destination is replaced on success.

    Requires Osmium and ogr2ogr on PATH for extraction, and Fiona, Shapely and
    PyProj for GeoPackage processing. Geometry repair is enabled by default."""

    @staticmethod
    def add_arguments(parser: argparse.ArgumentParser) -> None:
        """Register the operation-specific arguments."""
        from GeoVectorTools.osm_to_gpkg import add_cli_arguments

        add_cli_arguments(parser)

    def execute(self) -> None:
        """Execute the operation and propagate its original failure status."""
        from GeoVectorTools.osm_to_gpkg import execute_cli

        status = execute_cli(self.args)
        if status not in (None, 0):
            raise SystemExit(status)
