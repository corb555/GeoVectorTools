## Tools

GeoVectorTools provides command-line tools for extracting, transforming, enriching, analyzing, and 
matching geographic datasets including OpenStreetMap

### Geographic Matching

- **spatial_match** — Match external point datasets to OSM features using spatial proximity, fuzzy name matching, bidirectional candidate scoring, and one-to-one assignment.
- **geo_fuzzy_match** — Match geographic features using fuzzy names and spatial proximity.
- **elevation_fuzzy_match** — Match geographic features using names, coordinates, and elevation.
- **match_wikipedia** — Match OSM features to Wikipedia and Wikidata entities using identifiers, geographic context, and name disambiguation.


### Vector and Raster Processing

- **extract_gpkg** — Extract selected geographic features and attributes from GeoPackage datasets.
- **gpkg_calc** — Calculate derived GeoPackage attributes, including river weights based on catchment area and Strahler order.
- **river_rasterize** — Rasterize river geometries for terrain and cartographic processing.

### Data Import and Conversion

- **parse_smithsonian** — Convert Smithsonian Global Volcanism Program KML data into structured CSV records, including volcano locations, elevations, types, and descriptions.
- **text_substitution** — Apply configurable text replacement and normalization rules.

### Analysis and Scoring

- **compare_rankings** — Compare geographic feature rankings and identify changes in scores and ordering.
- **piecewise_score** — Apply configurable piecewise scoring functions.
- **generate_area_score** — Calculate area-based geographic importance scores.

### Feature Enrichment

- **enrich_features** — Enrich geographic features with derived spatial attributes and external data.
- **validate_elevation** — Validate and correct CSV elevations against DEM data, including missing, zero, and implausible values.
- **calculate_local_relief** — Calculate terrain relief around geographic points using DEM statistics and configurable sampling annuli; useful for identifying buttes, monoliths, and isolated peaks.
- **cache_wikipedia** — Retrieve and cache Wikipedia content for reuse across processing workflows.
- **wiki_categories** — Retrieve and analyze Wikipedia category information.
- **normalize_units** — Convert OSM measurements into consistent numeric units.
- **significant_tag_counter** — Count significant OSM tags for feature analysis and scoring.

### OpenStreetMap (OSM) Tools

- **extract_osm** — Extract OSM nodes, ways, and relations using configurable tag filters, attribute selection, unit normalization, and CSV output.
- **filter_osm** — Filter OSM datasets using configurable feature selection criteria.
- **calc_latlon** — Calculate representative coordinates for OSM polygons.

### Database and Publishing

- **publish_osm** — Publish processed OSM data to downstream destinations.
- **omt_statistics** — Generate statistics for OpenMapTiles data.
- **stats_db** — Retrieve and analyze geographic database statistics.
- **style_convertor** — Convert GL JS map style definitions from Martin source format to static pmtile format.