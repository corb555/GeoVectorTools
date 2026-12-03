"""Register vector commands without loading processing dependencies."""
from __future__ import annotations

from collections.abc import Sequence
from functools import lru_cache
from importlib.resources import files

from geo_framework.cli import CommandRegistry
from geo_framework.documentation_provider import DocumentationProvider, HelpRef
from GeoVectorTools.logger_formatter import configure_logging


@lru_cache(maxsize=1)
def _help_provider() -> DocumentationProvider | None:
    """Load the static catalog without importing processing modules."""
    resource = files("GeoVectorTools").joinpath("resources", "help.json")
    if not resource.is_file():
        return None
    return DocumentationProvider.from_packages({"GeoVectorTools": "GeoVectorTools"})


def _lookup_help(ref: HelpRef) -> str | None:
    """Resolve exact command documentation."""
    provider = _help_provider()
    return provider.get_help_text(ref) if provider is not None else None


registry = CommandRegistry(
    prog="geo-vector",
    package="GeoVectorTools",
    description="Geographic vector processing and feature enrichment utilities.",
    help_lookup=_lookup_help,
    configure_logging=lambda verbose: configure_logging(verbose=verbose),
)

registry.register('validate_elevation', target='GeoVectorTools.cli_commands.validate_elevation:ValidateElevation', group='Terrain and hydrology')
registry.register('lakeshore_slope', target='GeoVectorTools.cli_commands.lakeshore_slope:LakeshoreSlope', group='Terrain and hydrology')
registry.register('lake_synthetic_depth', target='GeoVectorTools.cli_commands.lake_synthetic_depth:LakeSyntheticDepth', group='Terrain and hydrology')
registry.register('render_lake_depth', target='GeoVectorTools.cli_commands.render_lake_depth:RenderLakeDepth', group='Terrain and hydrology')
registry.register('align_osm', target='GeoVectorTools.cli_commands.align_osm:AlignOsm', group='OSM processing')
registry.register('extract_features', target='GeoVectorTools.cli_commands.extract_features:ExtractFeatures', group='Vector and database processing')
registry.register('extract_osm', target='GeoVectorTools.cli_commands.extract_osm:ExtractOsm', group='OSM processing')
registry.register('extract_gpkg', target='GeoVectorTools.cli_commands.extract_gpkg:ExtractGpkg', group='Vector and database processing')
registry.register('gpkg_calc', target='GeoVectorTools.cli_commands.gpkg_calc:GpkgCalc', group='Vector and database processing')
registry.register('osm_to_gpkg', target='GeoVectorTools.cli_commands.osm_to_gpkg:OsmToGpkg', group='OSM processing')
registry.register('publish_osm', target='GeoVectorTools.cli_commands.publish_osm:PublishOsm', group='OSM processing')
registry.register('calc_latlon', target='GeoVectorTools.cli_commands.calc_latlon:CalcLatlon', group='OSM processing')
registry.register('cache_wikipedia', target='GeoVectorTools.cli_commands.cache_wikipedia:CacheWikipedia', group='Wikipedia enrichment')
registry.register('import_wikipedia', target='GeoVectorTools.cli_commands.import_wikipedia:ImportWikipedia', group='Wikipedia enrichment')
registry.register('wiki_categories', target='GeoVectorTools.cli_commands.wiki_categories:WikiCategories', group='Wikipedia enrichment')
registry.register('match_wikipedia', target='GeoVectorTools.cli_commands.match_wikipedia:MatchWikipedia', group='Wikipedia enrichment')
registry.register('geo_fuzzy_match', target='GeoVectorTools.cli_commands.geo_fuzzy_match:GeoFuzzyMatch', group='Feature enrichment')
registry.register('enrich_features', target='GeoVectorTools.cli_commands.enrich_features:EnrichFeatures', group='Feature enrichment')
registry.register('spatial_match', target='GeoVectorTools.cli_commands.spatial_match:SpatialMatch', group='Feature enrichment')
registry.register('river_rasterize', target='GeoVectorTools.cli_commands.river_rasterize:RiverRasterize', group='Terrain and hydrology')
registry.register('duplicate_score', target='GeoVectorTools.cli_commands.duplicate_score:DuplicateScore', group='Feature enrichment')
registry.register('osm_gpkg_reclassify', target='GeoVectorTools.cli_commands.osm_gpkg_reclassify:OsmGpkgReclassify', group='OSM processing')


def main(argv: Sequence[str] | None = None) -> int:
    """Dispatch a vector command and return its process exit status."""
    return registry.run(argv)


if __name__ == "__main__":
    raise SystemExit(main())
