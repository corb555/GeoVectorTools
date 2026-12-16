## `GeoVectorTools`

Geographic vector processing and feature enrichment utilities.

**Modules:**

Name | Description
---- | -----------
[`align_osm`](#GeoVectorTools.align_osm) | Extract OSM data covering the geographic extent of a template DEM.
[`cache_wikipedia`](#GeoVectorTools.cache_wikipedia) | Fetch raw Wikipedia/Wikidata metadata for OSM feature names.
[`calc_latlon`](#GeoVectorTools.calc_latlon) | calc_latlon.py
[`calculate_local_relief`](#GeoVectorTools.calculate_local_relief) | Calculate DEM-derived local relief around points in a CSV.
[`classification_schema`](#GeoVectorTools.classification_schema) | Cerberus schema for OSM extraction configuration only.
[`cli_commands`](#GeoVectorTools.cli_commands) | Command adapters for vector processing operations.
[`commands`](#GeoVectorTools.commands) | Register vector commands without loading processing dependencies.
[`compare_rankings`](#GeoVectorTools.compare_rankings) | Compares two scoring/ranking CSV files to analyze the impact of model changes.
[`dem_raster`](#GeoVectorTools.dem_raster) | Shared DEM sampling, relief calculations, and CSV parsing helpers.
[`duplicate_score`](#GeoVectorTools.duplicate_score) | Create a per-category enrichment CSV counting repeated single-token names.
[`elevation_fuzzy_match`](#GeoVectorTools.elevation_fuzzy_match) | A utility to match records based on name and elevation similarity.
[`enrich_features`](#GeoVectorTools.enrich_features) | Merge named enrichment CSVs into a base CSV.
[`enrichment_manager`](#GeoVectorTools.enrichment_manager) | 
[`extract_features`](#GeoVectorTools.extract_features) | Export a geographically bounded PostGIS category population to CSV.
[`extract_gpkg`](#GeoVectorTools.extract_gpkg) | Extract GeoPackage layers to the extent and CRS of a reference raster.
[`extract_osm`](#GeoVectorTools.extract_osm) | Extracts configured features and tags from an OSM file to a CSV file.
[`feature_normalization`](#GeoVectorTools.feature_normalization) | Independent, pure normalization of approved source attributes.
[`filter_osm`](#GeoVectorTools.filter_osm) | filter_osm.py
[`filter_wikipedia_cache_tsv`](#GeoVectorTools.filter_wikipedia_cache_tsv) | Create a TSV subset of Wikipedia cache records with wikipedia_length > 0.
[`generate_area_score`](#GeoVectorTools.generate_area_score) | Generates a category-aware 'area_score' from raw OSM feature area.
[`geo_fuzzy_match`](#GeoVectorTools.geo_fuzzy_match) | A generic utility to link records between two geospatial datasets.
[`gpkg_calc`](#GeoVectorTools.gpkg_calc) | Calculate a named derived column in a GeoPackage layer.
[`import_wikipedia_cache`](#GeoVectorTools.import_wikipedia_cache) | One-time, offline migration of the schema-v2 Wikipedia JSON cache to SQLite.
[`lake_synthetic_depth`](#GeoVectorTools.lake_synthetic_depth) | Generate illustrative lake and river depths from mapped water polygons.
[`lakeshore_slope`](#GeoVectorTools.lakeshore_slope) | Estimate shoreline slope for each lake polygon in a GeoPackage and output in a CSV.
[`logger_formatter`](#GeoVectorTools.logger_formatter) | Consistent severity logging and transient CLI progress output.
[`match_wikipedia`](#GeoVectorTools.match_wikipedia) | Validate cached Wikipedia/Wikidata lookups and build trusted output.
[`normalize_units`](#GeoVectorTools.normalize_units) | 
[`osm_data`](#GeoVectorTools.osm_data) | 
[`osm_gpkg_reclassify`](#GeoVectorTools.osm_gpkg_reclassify) | Classify OSM GeoPackage polygons into ordered, named thematic layers.
[`osm_handler`](#GeoVectorTools.osm_handler) | 
[`osm_reclassify_schema`](#GeoVectorTools.osm_reclassify_schema) | Dependency-light schema for ordered OSM vector reclassification.
[`osm_to_gpkg`](#GeoVectorTools.osm_to_gpkg) | Extract OSM features into one or more validated GeoPackage layers.
[`parse_smithsonian`](#GeoVectorTools.parse_smithsonian) | Convert Smithsonian Global Volcanism Program KML placemarks to CSV.
[`piecewise_score`](#GeoVectorTools.piecewise_score) | 
[`publish_osm`](#GeoVectorTools.publish_osm) | Publishes a classified OSM file to a PostGIS database using osm2pgsql.
[`render_lake_depth`](#GeoVectorTools.render_lake_depth) | Render synthetic lake depths as shaded, transparent water colors.
[`river_rasterize`](#GeoVectorTools.river_rasterize) | Rasterize weighted river centerlines onto the exact grid of a reference raster.
[`run_extract_osm`](#GeoVectorTools.run_extract_osm) | Executable script for  Pure OSM feature extraction.
[`significant_tag_counter`](#GeoVectorTools.significant_tag_counter) | Count significant OSM tag keys using explicit exclusion and grouping rules.
[`spatial_matcher`](#GeoVectorTools.spatial_matcher) | Generic point-to-point matching utilities.
[`stats_db`](#GeoVectorTools.stats_db) | 
[`style_convertor`](#GeoVectorTools.style_convertor) | Convert a development MapLibre style to use statically hosted resources.
[`text_similarity`](#GeoVectorTools.text_similarity) | Normalize and compare real-world entity names.
[`util`](#GeoVectorTools.util) | 
[`validate_elevation`](#GeoVectorTools.validate_elevation) | Validate PostGIS OSM peak elevations against a DEM, with resumable batch commits.
[`vector_layer_config`](#GeoVectorTools.vector_layer_config) | Strict, database-independent parser and semantic validator for VectorLayers v1.
[`wiki_cache_repository`](#GeoVectorTools.wiki_cache_repository) | SQLite persistence for the existing schema-v2 Wikipedia/Wikidata cache.
[`wiki_categories`](#GeoVectorTools.wiki_categories) | Build and incrementally update a local Wikidata category cache.
[`wikipedia`](#GeoVectorTools.wikipedia) | 
[`yaml_config`](#GeoVectorTools.yaml_config) | 

### `GeoVectorTools.align_osm`

Extract OSM data covering the geographic extent of a template DEM.

The DEM may use any Rasterio-supported CRS. Its bounds are transformed to an
EPSG:4326 longitude/latitude bounding box for ``osmium extract``. The result
is an OSM extract, not a geometrically clipped or raster-aligned dataset.

**Functions:**

Name | Description
---- | -----------
[`add_cli_arguments`](#GeoVectorTools.align_osm.add_cli_arguments) | Register operation-specific command-line arguments.
[`align_osm`](#GeoVectorTools.align_osm.align_osm) | Create an OSM extract around the template raster's geographic extent.
[`execute_cli`](#GeoVectorTools.align_osm.execute_cli) | Execute the operation with parsed arguments and return its original status.
[`template_bbox`](#GeoVectorTools.align_osm.template_bbox) | Return the raster extent as a WGS84 longitude/latitude envelope.

#### `GeoVectorTools.align_osm.add_cli_arguments`

```python
add_cli_arguments(parser: argparse.ArgumentParser) -> None
```

Register operation-specific command-line arguments.

#### `GeoVectorTools.align_osm.align_osm`

```python
align_osm(source: Path, template: Path, output: Path, *, overwrite: bool = False) -> None
```

Create an OSM extract around the template raster's geographic extent.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`source` | <code>[Path](#pathlib.Path)</code> | Input OSM PBF path. | *required*
`template` | <code>[Path](#pathlib.Path)</code> | Georeferenced template DEM. | *required*
`output` | <code>[Path](#pathlib.Path)</code> | Destination OSM PBF path. | *required*
`overwrite` | <code>[bool](#bool)</code> | Replace an existing destination only on successful extraction. | <code>False</code>

**Raises:**

Type | Description
---- | -----------
<code>[FileNotFoundError](#FileNotFoundError)</code> | If a required input or Osmium binary is missing.
<code>[FileExistsError](#FileExistsError)</code> | If output exists without overwrite enabled.
<code>[ValueError](#ValueError)</code> | If paths or template geometry are invalid.
<code>[RuntimeError](#RuntimeError)</code> | If the Osmium command fails.

#### `GeoVectorTools.align_osm.execute_cli`

```python
execute_cli(args: argparse.Namespace) -> int | None
```

Execute the operation with parsed arguments and return its original status.

#### `GeoVectorTools.align_osm.template_bbox`

```python
template_bbox(dem_path: Path) -> tuple[float, float, float, float]
```

Return the raster extent as a WGS84 longitude/latitude envelope.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`dem_path` | <code>[Path](#pathlib.Path)</code> | Raster used to determine the target geographic extent. | *required*

**Returns:**

Type | Description
---- | -----------
<code>[tuple](#tuple)[[float](#float), [float](#float), [float](#float), [float](#float)]</code> | Bounds as ``(west, south, east, north)`` in EPSG:4326.

**Raises:**

Type | Description
---- | -----------
<code>[ValueError](#ValueError)</code> | If the raster lacks valid georeferencing or bounds.
<code>[RasterioIOError](#rasterio.errors.RasterioIOError)</code> | If the raster cannot be read.

### `GeoVectorTools.cache_wikipedia`

Fetch raw Wikipedia/Wikidata metadata for OSM feature names.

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

<details class="wikipedia-cache-identity-remains-the-normalized-title-requested-by-this-pipeline" open markdown="1">
<summary>Wikipedia cache identity remains the normalized title requested by this pipeline</summary>

"lang:Requested Title"

</details>

Wikidata cache identity is the QID itself.

DATA INTEGRITY:
Required API fields raise if missing. Do not hide schema/programming errors with
fabricated defaults. Optional API fields use explicit documented absence states.
Unknown numeric data is represented by None, never by 0.

**Functions:**

Name | Description
---- | -----------
[`add_cli_arguments`](#GeoVectorTools.cache_wikipedia.add_cli_arguments) | Register operation-specific command-line arguments.
[`augment_lookup_name`](#GeoVectorTools.cache_wikipedia.augment_lookup_name) | Add configured category context to short ambiguous fallback names.
[`deduplicate_titles`](#GeoVectorTools.cache_wikipedia.deduplicate_titles) | Keep first spelling, ignoring case and surrounding whitespace.
[`execute_cli`](#GeoVectorTools.cache_wikipedia.execute_cli) | Execute the operation with parsed arguments and return its original status.
[`load_lookup_preprocessing`](#GeoVectorTools.cache_wikipedia.load_lookup_preprocessing) | Load and validate category-specific lookup preprocessing rules.
[`normalize_fallback_title`](#GeoVectorTools.cache_wikipedia.normalize_fallback_title) | Normalize an OSM name for fallback Wikipedia lookup.
[`parse_wiki_tag`](#GeoVectorTools.cache_wikipedia.parse_wiki_tag) | Parse a reference or preprocess a fallback title.
[`parse_wikidata_tag`](#GeoVectorTools.cache_wikipedia.parse_wikidata_tag) | Parse an OSM Wikidata tag or Wikidata URL into a QID.
[`read_force_titles`](#GeoVectorTools.cache_wikipedia.read_force_titles) | Read one Wikipedia title per line; ignore blank and comment lines.
[`read_validated_csv`](#GeoVectorTools.cache_wikipedia.read_validated_csv) | Read a CSV with distinct file, header, and column diagnostics.
[`replace_lookup_phrases`](#GeoVectorTools.cache_wikipedia.replace_lookup_phrases) | Replace complete phrases in a fallback name using category rules.
[`trace_lookup_rows`](#GeoVectorTools.cache_wikipedia.trace_lookup_rows) | Report preprocessing and cached results for selected feature names.
[`write_marker_file`](#GeoVectorTools.cache_wikipedia.write_marker_file) | Atomically create or refresh the profile-specific success marker.

#### `GeoVectorTools.cache_wikipedia.add_cli_arguments`

```python
add_cli_arguments(parser: argparse.ArgumentParser) -> None
```

Register operation-specific command-line arguments.

#### `GeoVectorTools.cache_wikipedia.augment_lookup_name`

```python
augment_lookup_name(item_name: str, sub_category: str | None, augment_context: Dict[str, Dict[str, object]]) -> str
```

Add configured category context to short ambiguous fallback names.

#### `GeoVectorTools.cache_wikipedia.deduplicate_titles`

```python
deduplicate_titles(titles: list[str]) -> list[str]
```

Keep first spelling, ignoring case and surrounding whitespace.

#### `GeoVectorTools.cache_wikipedia.execute_cli`

```python
execute_cli(args: argparse.Namespace) -> int | None
```

Execute the operation with parsed arguments and return its original status.

#### `GeoVectorTools.cache_wikipedia.load_lookup_preprocessing`

```python
load_lookup_preprocessing(config_path: Path) -> Dict[str, Any]
```

Load and validate category-specific lookup preprocessing rules.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`config_path` | <code>[Path](#pathlib.Path)</code> | YAML containing optional ``augment_context`` and ``normalize_phrases`` mappings. Existing augmentation-only files remain valid. | *required*

**Returns:**

Type | Description
---- | -----------
<code>[Dict](#typing.Dict)[[str](#str), [Any](#typing.Any)]</code> | Configuration containing both rule mappings.

**Raises:**

Type | Description
---- | -----------
<code>[ValueError](#ValueError)</code> | If the file cannot be read or rules are invalid.

#### `GeoVectorTools.cache_wikipedia.normalize_fallback_title`

```python
normalize_fallback_title(item_name: str) -> str
```

Normalize an OSM name for fallback Wikipedia lookup.

#### `GeoVectorTools.cache_wikipedia.parse_wiki_tag`

```python
parse_wiki_tag(row, wiki_col: str, name_col: str, sub_category_col: str, augment_context: Dict[str, Dict[str, object]], normalize_phrases: Dict[str, Dict[str, object]] | None = None) -> Tuple[str, str] | None
```

Parse a reference or preprocess a fallback title.

Explicit Wikipedia references bypass all category rules. Fallback names
undergo whitespace normalization, phrase replacement, then augmentation.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`row` |  | Input feature row. | *required*
`wiki_col` | <code>[str](#str)</code> | Column containing explicit Wikipedia references. | *required*
`name_col` | <code>[str](#str)</code> | Column containing the fallback feature name. | *required*
`sub_category_col` | <code>[str](#str)</code> | Column containing the exact category key. | *required*
`augment_context` | <code>[Dict](#typing.Dict)[[str](#str), [Dict](#typing.Dict)[[str](#str), [object](#object)]]</code> | Short-name augmentation rules. | *required*
`normalize_phrases` | <code>[Dict](#typing.Dict)[[str](#str), [Dict](#typing.Dict)[[str](#str), [object](#object)]] \| None</code> | Optional phrase replacement rules. | <code>None</code>

**Returns:**

Type | Description
---- | -----------
<code>[Tuple](#typing.Tuple)[[str](#str), [str](#str)] \| None</code> | Language and lookup title, or None if neither reference nor name exists.

#### `GeoVectorTools.cache_wikipedia.parse_wikidata_tag`

```python
parse_wikidata_tag(value: object) -> str | None
```

Parse an OSM Wikidata tag or Wikidata URL into a QID.

#### `GeoVectorTools.cache_wikipedia.read_force_titles`

```python
read_force_titles(path: Path) -> list[str]
```

Read one Wikipedia title per line; ignore blank and comment lines.

#### `GeoVectorTools.cache_wikipedia.read_validated_csv`

```python
read_validated_csv(path: Path, *, required_columns, **read_csv_kwargs) -> pd.DataFrame
```

Read a CSV with distinct file, header, and column diagnostics.

A header-only CSV is structurally valid; the caller decides whether zero
data rows are acceptable. Does not alter the input or create missing fields.

#### `GeoVectorTools.cache_wikipedia.replace_lookup_phrases`

```python
replace_lookup_phrases(item_name: str, sub_category: str | None, normalize_phrases: Dict[str, Dict[str, object]]) -> str
```

Replace complete phrases in a fallback name using category rules.

Rules run once each in YAML order. Matching is case-insensitive, accepts
whitespace between phrase words, and requires word boundaries around the
entire phrase. Source and replacement text are literal, not regex syntax.
Replacement capitalization is exactly as configured. No length limit applies.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`item_name` | <code>[str](#str)</code> | Normalized fallback feature name. | *required*
`sub_category` | <code>[str](#str) \| None</code> | Exact category key, or None when unavailable. | *required*
`normalize_phrases` | <code>[Dict](#typing.Dict)[[str](#str), [Dict](#typing.Dict)[[str](#str), [object](#object)]]</code> | Validated category rules from the YAML file. | *required*

**Returns:**

Type | Description
---- | -----------
<code>[str](#str)</code> | Name with configured replacements applied and whitespace normalized.

#### `GeoVectorTools.cache_wikipedia.trace_lookup_rows`

```python
trace_lookup_rows(df, args, preprocessing: Dict[str, Any]) -> Set[str]
```

Report preprocessing and cached results for selected feature names.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`df` |  | Input rows with parsed_wiki already populated. | *required*
`args` |  | CLI arguments, including repeatable trace_name values. | *required*
`preprocessing` | <code>[Dict](#typing.Dict)[[str](#str), [Any](#typing.Any)]</code> | Validated preprocessing configuration. | *required*

**Returns:**

Type | Description
---- | -----------
<code>[Set](#typing.Set)[[str](#str)]</code> | Final titles to trace during Wikipedia fetching in the selected language.

#### `GeoVectorTools.cache_wikipedia.write_marker_file`

```python
write_marker_file(path: Path) -> None
```

Atomically create or refresh the profile-specific success marker.

### `GeoVectorTools.calc_latlon`

calc_latlon.py

This script reads an OpenStreetMap (OSM) file, extracts polygon AND linestring features
to geojson, calculates their area/length and centroid (latitude/longitude), and
exports the results to a CSV file.

**Functions:**

Name | Description
---- | -----------
[`add_cli_arguments`](#GeoVectorTools.calc_latlon.add_cli_arguments) | Register operation-specific command-line arguments.
[`compute_geometry_metrics`](#GeoVectorTools.calc_latlon.compute_geometry_metrics) | Calculates centroid and area.
[`create_filtered_geojson`](#GeoVectorTools.calc_latlon.create_filtered_geojson) | Creates a filtered GeoJSON file using osmium.
[`execute_cli`](#GeoVectorTools.calc_latlon.execute_cli) | Execute the operation with parsed arguments and return its original status.
[`log_filters`](#GeoVectorTools.calc_latlon.log_filters) | Log the configured OSM tag filters.

#### `GeoVectorTools.calc_latlon.add_cli_arguments`

```python
add_cli_arguments(parser: argparse.ArgumentParser) -> None
```

Register operation-specific command-line arguments.

#### `GeoVectorTools.calc_latlon.compute_geometry_metrics`

```python
compute_geometry_metrics(geometry)
```

Calculates centroid and area.
For Polygons: Returns projected Area.
For LineStrings: Returns 0.0 Area (Length is calculated but we return 0 for CSV consistency).

#### `GeoVectorTools.calc_latlon.create_filtered_geojson`

```python
create_filtered_geojson(geojson_path: Path, osm_path: Path, filter_map: dict) -> bool
```

Creates a filtered GeoJSON file using osmium.

#### `GeoVectorTools.calc_latlon.execute_cli`

```python
execute_cli(args: argparse.Namespace) -> int | None
```

Execute the operation with parsed arguments and return its original status.

#### `GeoVectorTools.calc_latlon.log_filters`

```python
log_filters(filter_map: dict) -> None
```

Log the configured OSM tag filters.

### `GeoVectorTools.calculate_local_relief`

Calculate DEM-derived local relief around points in a CSV.

Each requested annulus supplies the median and 25th-percentile relief above
surrounding terrain, useful for buttes, towers, and isolated mountains.

**Functions:**

Name | Description
---- | -----------
[`add_local_relief`](#GeoVectorTools.calculate_local_relief.add_local_relief) | Add DEM-derived local-relief columns to a CSV.
[`main`](#GeoVectorTools.calculate_local_relief.main) | Run the local-relief CLI.
[`parse_args`](#GeoVectorTools.calculate_local_relief.parse_args) | Parse the local-relief command line.
[`parse_relief_ring`](#GeoVectorTools.calculate_local_relief.parse_relief_ring) | Parse ``INNER:OUTER`` meters into a :class:`ReliefRing`.

#### `GeoVectorTools.calculate_local_relief.add_local_relief`

```python
add_local_relief(input_csv: Path, dem_path: Path, output_csv: Path, *, rings: tuple[ReliefRing, ...], minimum_valid_fraction: float = DEFAULT_MINIMUM_VALID_FRACTION, output_column_prefix: str = DEFAULT_RELIEF_COLUMN_PREFIX, lat_column: str = DEFAULT_LAT_COLUMN, lon_column: str = DEFAULT_LON_COLUMN, limit: int | None = None) -> None
```

Add DEM-derived local-relief columns to a CSV.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`input_csv` | <code>[Path](#pathlib.Path)</code> | Source CSV containing latitude and longitude. | *required*
`dem_path` | <code>[Path](#pathlib.Path)</code> | DEM raster used for terrain measurements. | *required*
`output_csv` | <code>[Path](#pathlib.Path)</code> | Destination CSV. | *required*
`rings` | <code>[tuple](#tuple)[[ReliefRing](#dem_raster.ReliefRing), ...]</code> | Annuli used to measure surrounding terrain. | *required*
`minimum_valid_fraction` | <code>[float](#float)</code> | Minimum valid DEM coverage required per annulus. | <code>[DEFAULT_MINIMUM_VALID_FRACTION](#GeoVectorTools.calculate_local_relief.DEFAULT_MINIMUM_VALID_FRACTION)</code>
`output_column_prefix` | <code>[str](#str)</code> | Prefix used for generated relief columns. | <code>[DEFAULT_RELIEF_COLUMN_PREFIX](#GeoVectorTools.calculate_local_relief.DEFAULT_RELIEF_COLUMN_PREFIX)</code>
`lat_column` | <code>[str](#str)</code> | Latitude column name. | <code>[DEFAULT_LAT_COLUMN](#GeoVectorTools.calculate_local_relief.DEFAULT_LAT_COLUMN)</code>
`lon_column` | <code>[str](#str)</code> | Longitude column name. | <code>[DEFAULT_LON_COLUMN](#GeoVectorTools.calculate_local_relief.DEFAULT_LON_COLUMN)</code>
`limit` | <code>[int](#int) \| None</code> | Optional maximum number of rows to process. | <code>None</code>

#### `GeoVectorTools.calculate_local_relief.main`

```python
main() -> None
```

Run the local-relief CLI.

#### `GeoVectorTools.calculate_local_relief.parse_args`

```python
parse_args() -> argparse.Namespace
```

Parse the local-relief command line.

#### `GeoVectorTools.calculate_local_relief.parse_relief_ring`

```python
parse_relief_ring(value: str) -> ReliefRing
```

Parse ``INNER:OUTER`` meters into a :class:`ReliefRing`.

### `GeoVectorTools.classification_schema`

Cerberus schema for OSM extraction configuration only.

The named CSV merge rules belong in a separate *_enrichment.yml file and
are validated by EnrichFeatures. They are not part of FEATURES_CONFIG_SCHEMA.

### `GeoVectorTools.cli_commands`

Command adapters for vector processing operations.

**Modules:**

Name | Description
---- | -----------
[`align_osm`](#GeoVectorTools.cli_commands.align_osm) | CLI adapter for align_osm.
[`cache_wikipedia`](#GeoVectorTools.cli_commands.cache_wikipedia) | CLI adapter for cache_wikipedia.
[`calc_latlon`](#GeoVectorTools.cli_commands.calc_latlon) | CLI adapter for calc_latlon.
[`duplicate_score`](#GeoVectorTools.cli_commands.duplicate_score) | CLI adapter for duplicate_score.
[`enrich_features`](#GeoVectorTools.cli_commands.enrich_features) | CLI adapter for enrich_features.
[`errors`](#GeoVectorTools.cli_commands.errors) | Preserve the original CLI usage and execution failure statuses.
[`extract_features`](#GeoVectorTools.cli_commands.extract_features) | CLI adapter for extract_features.
[`extract_gpkg`](#GeoVectorTools.cli_commands.extract_gpkg) | CLI adapter for extract_gpkg.
[`extract_osm`](#GeoVectorTools.cli_commands.extract_osm) | CLI adapter for extract_osm.
[`geo_fuzzy_match`](#GeoVectorTools.cli_commands.geo_fuzzy_match) | CLI adapter for geo_fuzzy_match.
[`gpkg_calc`](#GeoVectorTools.cli_commands.gpkg_calc) | CLI adapter for gpkg_calc.
[`import_wikipedia`](#GeoVectorTools.cli_commands.import_wikipedia) | CLI adapter for import_wikipedia.
[`lake_synthetic_depth`](#GeoVectorTools.cli_commands.lake_synthetic_depth) | CLI adapter for lake_synthetic_depth.
[`lakeshore_slope`](#GeoVectorTools.cli_commands.lakeshore_slope) | CLI adapter for lakeshore_slope.
[`match_wikipedia`](#GeoVectorTools.cli_commands.match_wikipedia) | CLI adapter for match_wikipedia.
[`osm_gpkg_reclassify`](#GeoVectorTools.cli_commands.osm_gpkg_reclassify) | CLI adapter for osm_gpkg_reclassify.
[`osm_to_gpkg`](#GeoVectorTools.cli_commands.osm_to_gpkg) | CLI adapter for osm_to_gpkg.
[`publish_osm`](#GeoVectorTools.cli_commands.publish_osm) | CLI adapter for publish_osm.
[`render_lake_depth`](#GeoVectorTools.cli_commands.render_lake_depth) | CLI adapter for render_lake_depth.
[`river_rasterize`](#GeoVectorTools.cli_commands.river_rasterize) | CLI adapter for river_rasterize.
[`spatial_match`](#GeoVectorTools.cli_commands.spatial_match) | CLI adapter for spatial_match.
[`validate_elevation`](#GeoVectorTools.cli_commands.validate_elevation) | CLI adapter for validate_elevation.
[`wiki_categories`](#GeoVectorTools.cli_commands.wiki_categories) | CLI adapter for wiki_categories.

#### `GeoVectorTools.cli_commands.align_osm`

CLI adapter for align_osm.

**Classes:**

Name | Description
---- | -----------
[`AlignOsm`](#GeoVectorTools.cli_commands.align_osm.AlignOsm) | Extract OSM data covering the geographic extent of a template DEM.

##### `GeoVectorTools.cli_commands.align_osm.AlignOsm`

Bases: <code>[Command](#geo_framework.cli.Command)</code>

Extract OSM data covering the geographic extent of a template DEM.

The DEM may use any Rasterio-supported CRS. Its bounds are transformed to an
EPSG:4326 longitude/latitude bounding box for ``osmium extract``. The result
is an OSM extract, not a geometrically clipped or raster-aligned dataset.

**Functions:**

Name | Description
---- | -----------
[`add_arguments`](#GeoVectorTools.cli_commands.align_osm.AlignOsm.add_arguments) | Register the operation-specific arguments.
[`execute`](#GeoVectorTools.cli_commands.align_osm.AlignOsm.execute) | Execute the operation and propagate its original failure status.

###### `GeoVectorTools.cli_commands.align_osm.AlignOsm.add_arguments`

```python
add_arguments(parser: argparse.ArgumentParser) -> None
```

Register the operation-specific arguments.

###### `GeoVectorTools.cli_commands.align_osm.AlignOsm.execute`

```python
execute() -> None
```

Execute the operation and propagate its original failure status.

#### `GeoVectorTools.cli_commands.cache_wikipedia`

CLI adapter for cache_wikipedia.

**Classes:**

Name | Description
---- | -----------
[`CacheWikipedia`](#GeoVectorTools.cli_commands.cache_wikipedia.CacheWikipedia) | Fetch raw Wikipedia/Wikidata metadata for OSM feature names.

##### `GeoVectorTools.cli_commands.cache_wikipedia.CacheWikipedia`

Bases: <code>[Command](#geo_framework.cli.Command)</code>

Fetch raw Wikipedia/Wikidata metadata for OSM feature names.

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

<details class="wikipedia-cache-identity-remains-the-normalized-title-requested-by-this-pipeline" open markdown="1">
<summary>Wikipedia cache identity remains the normalized title requested by this pipeline</summary>

"lang:Requested Title"

</details>

Wikidata cache identity is the QID itself.

DATA INTEGRITY:
Required API fields raise if missing. Do not hide schema/programming errors with
fabricated defaults. Optional API fields use explicit documented absence states.
Unknown numeric data is represented by None, never by 0.

**Functions:**

Name | Description
---- | -----------
[`add_arguments`](#GeoVectorTools.cli_commands.cache_wikipedia.CacheWikipedia.add_arguments) | Register the operation-specific arguments.
[`execute`](#GeoVectorTools.cli_commands.cache_wikipedia.CacheWikipedia.execute) | Execute the operation and propagate its original failure status.

###### `GeoVectorTools.cli_commands.cache_wikipedia.CacheWikipedia.add_arguments`

```python
add_arguments(parser: argparse.ArgumentParser) -> None
```

Register the operation-specific arguments.

###### `GeoVectorTools.cli_commands.cache_wikipedia.CacheWikipedia.execute`

```python
execute() -> None
```

Execute the operation and propagate its original failure status.

#### `GeoVectorTools.cli_commands.calc_latlon`

CLI adapter for calc_latlon.

**Classes:**

Name | Description
---- | -----------
[`CalcLatlon`](#GeoVectorTools.cli_commands.calc_latlon.CalcLatlon) | calc_latlon.py

##### `GeoVectorTools.cli_commands.calc_latlon.CalcLatlon`

Bases: <code>[Command](#geo_framework.cli.Command)</code>

calc_latlon.py

This script reads an OpenStreetMap (OSM) file, extracts polygon AND linestring features
to geojson, calculates their area/length and centroid (latitude/longitude), and
exports the results to a CSV file.

**Functions:**

Name | Description
---- | -----------
[`add_arguments`](#GeoVectorTools.cli_commands.calc_latlon.CalcLatlon.add_arguments) | Register the operation-specific arguments.
[`execute`](#GeoVectorTools.cli_commands.calc_latlon.CalcLatlon.execute) | Execute the operation and propagate its original failure status.

###### `GeoVectorTools.cli_commands.calc_latlon.CalcLatlon.add_arguments`

```python
add_arguments(parser: argparse.ArgumentParser) -> None
```

Register the operation-specific arguments.

###### `GeoVectorTools.cli_commands.calc_latlon.CalcLatlon.execute`

```python
execute() -> None
```

Execute the operation and propagate its original failure status.

#### `GeoVectorTools.cli_commands.duplicate_score`

CLI adapter for duplicate_score.

**Classes:**

Name | Description
---- | -----------
[`DuplicateScore`](#GeoVectorTools.cli_commands.duplicate_score.DuplicateScore) | Create a per-category enrichment CSV counting repeated single-token names.

##### `GeoVectorTools.cli_commands.duplicate_score.DuplicateScore`

Bases: <code>[Command](#geo_framework.cli.Command)</code>

Create a per-category enrichment CSV counting repeated single-token names.

The input is one ranking population (for example, USWest geology). Counts
are case-insensitive, include the feature itself, and are calculated only
across single-token names. Multiword and empty names are omitted from output.

<details class="example" open markdown="1">
<summary>Example</summary>

geo-vector duplicate_score         --input build/uswest/interim/uswest_geology_base_features.csv         --id-column osm_id         --output data/external/uswest_geology_duplicate_score_enrich.csv         --verbose

</details>

**Functions:**

Name | Description
---- | -----------
[`add_arguments`](#GeoVectorTools.cli_commands.duplicate_score.DuplicateScore.add_arguments) | Register the operation-specific arguments.
[`execute`](#GeoVectorTools.cli_commands.duplicate_score.DuplicateScore.execute) | Execute the operation and propagate its original failure status.

###### `GeoVectorTools.cli_commands.duplicate_score.DuplicateScore.add_arguments`

```python
add_arguments(parser: argparse.ArgumentParser) -> None
```

Register the operation-specific arguments.

###### `GeoVectorTools.cli_commands.duplicate_score.DuplicateScore.execute`

```python
execute() -> None
```

Execute the operation and propagate its original failure status.

#### `GeoVectorTools.cli_commands.enrich_features`

CLI adapter for enrich_features.

**Classes:**

Name | Description
---- | -----------
[`EnrichFeatures`](#GeoVectorTools.cli_commands.enrich_features.EnrichFeatures) | Merge named enrichment CSVs into a base CSV.

##### `GeoVectorTools.cli_commands.enrich_features.EnrichFeatures`

Bases: <code>[Command](#geo_framework.cli.Command)</code>

Merge named enrichment CSVs into a base CSV.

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
The utility is independent of the caller and of the CSVs' subject matter.

**Functions:**

Name | Description
---- | -----------
[`add_arguments`](#GeoVectorTools.cli_commands.enrich_features.EnrichFeatures.add_arguments) | Register the operation-specific arguments.
[`execute`](#GeoVectorTools.cli_commands.enrich_features.EnrichFeatures.execute) | Execute the operation and propagate its original failure status.

###### `GeoVectorTools.cli_commands.enrich_features.EnrichFeatures.add_arguments`

```python
add_arguments(parser: argparse.ArgumentParser) -> None
```

Register the operation-specific arguments.

###### `GeoVectorTools.cli_commands.enrich_features.EnrichFeatures.execute`

```python
execute() -> None
```

Execute the operation and propagate its original failure status.

#### `GeoVectorTools.cli_commands.errors`

Preserve the original CLI usage and execution failure statuses.

**Functions:**

Name | Description
---- | -----------
[`exit_with_message`](#GeoVectorTools.cli_commands.errors.exit_with_message) | Emit a diagnostic and terminate with the requested process status.
[`usage_error`](#GeoVectorTools.cli_commands.errors.usage_error) | Report invalid combinations of parsed arguments and exit with status 2.

##### `GeoVectorTools.cli_commands.errors.exit_with_message`

```python
exit_with_message(status: int, message: str) -> None
```

Emit a diagnostic and terminate with the requested process status.

##### `GeoVectorTools.cli_commands.errors.usage_error`

```python
usage_error(message: str) -> None
```

Report invalid combinations of parsed arguments and exit with status 2.

#### `GeoVectorTools.cli_commands.extract_features`

CLI adapter for extract_features.

**Classes:**

Name | Description
---- | -----------
[`ExtractFeatures`](#GeoVectorTools.cli_commands.extract_features.ExtractFeatures) | Export a geographically bounded PostGIS category population to CSV.

##### `GeoVectorTools.cli_commands.extract_features.ExtractFeatures`

Bases: <code>[Command](#geo_framework.cli.Command)</code>

Export a geographically bounded PostGIS category population to CSV.

Run: python -m TileWorks.extract_features --config config/omt_peaks.yml      --bbox '-126,24.5,-102,50' --database 'host=localhost dbname=gis'      --output build/peaks_base_features.csv

Requires PyYAML and psycopg 3 (pip install 'psycopg[binary]' PyYAML).
View owns eligibility; profile owns exported columns; normalization is pure.

**Functions:**

Name | Description
---- | -----------
[`add_arguments`](#GeoVectorTools.cli_commands.extract_features.ExtractFeatures.add_arguments) | Register the operation-specific arguments.
[`execute`](#GeoVectorTools.cli_commands.extract_features.ExtractFeatures.execute) | Execute the operation and propagate its original failure status.

###### `GeoVectorTools.cli_commands.extract_features.ExtractFeatures.add_arguments`

```python
add_arguments(parser: argparse.ArgumentParser) -> None
```

Register the operation-specific arguments.

###### `GeoVectorTools.cli_commands.extract_features.ExtractFeatures.execute`

```python
execute() -> None
```

Execute the operation and propagate its original failure status.

#### `GeoVectorTools.cli_commands.extract_gpkg`

CLI adapter for extract_gpkg.

**Classes:**

Name | Description
---- | -----------
[`ExtractGpkg`](#GeoVectorTools.cli_commands.extract_gpkg.ExtractGpkg) | Extract GeoPackage layers to the extent and CRS of a reference raster.

##### `GeoVectorTools.cli_commands.extract_gpkg.ExtractGpkg`

Bases: <code>[Command](#geo_framework.cli.Command)</code>

Extract GeoPackage layers to the extent and CRS of a reference raster.

**Functions:**

Name | Description
---- | -----------
[`add_arguments`](#GeoVectorTools.cli_commands.extract_gpkg.ExtractGpkg.add_arguments) | Register the operation-specific arguments.
[`execute`](#GeoVectorTools.cli_commands.extract_gpkg.ExtractGpkg.execute) | Execute the operation and propagate its original failure status.

###### `GeoVectorTools.cli_commands.extract_gpkg.ExtractGpkg.add_arguments`

```python
add_arguments(parser: argparse.ArgumentParser) -> None
```

Register the operation-specific arguments.

###### `GeoVectorTools.cli_commands.extract_gpkg.ExtractGpkg.execute`

```python
execute() -> None
```

Execute the operation and propagate its original failure status.

#### `GeoVectorTools.cli_commands.extract_osm`

CLI adapter for extract_osm.

**Classes:**

Name | Description
---- | -----------
[`ExtractOsm`](#GeoVectorTools.cli_commands.extract_osm.ExtractOsm) | Executable script for  Pure OSM feature extraction.

##### `GeoVectorTools.cli_commands.extract_osm.ExtractOsm`

Bases: <code>[Command](#geo_framework.cli.Command)</code>

Executable script for  Pure OSM feature extraction.

This script handles command-line argument parsing and orchestrates the osm extraction
process by configuring and running the ExtractOsm class. It reads an OSM file
and produces a base features CSV without any external data enrichment.

**Functions:**

Name | Description
---- | -----------
[`add_arguments`](#GeoVectorTools.cli_commands.extract_osm.ExtractOsm.add_arguments) | Register the operation-specific arguments.
[`execute`](#GeoVectorTools.cli_commands.extract_osm.ExtractOsm.execute) | Execute the operation and propagate its original failure status.

###### `GeoVectorTools.cli_commands.extract_osm.ExtractOsm.add_arguments`

```python
add_arguments(parser: argparse.ArgumentParser) -> None
```

Register the operation-specific arguments.

###### `GeoVectorTools.cli_commands.extract_osm.ExtractOsm.execute`

```python
execute() -> None
```

Execute the operation and propagate its original failure status.

#### `GeoVectorTools.cli_commands.geo_fuzzy_match`

CLI adapter for geo_fuzzy_match.

**Classes:**

Name | Description
---- | -----------
[`GeoFuzzyMatch`](#GeoVectorTools.cli_commands.geo_fuzzy_match.GeoFuzzyMatch) | A generic utility to link records between two geospatial datasets.

##### `GeoVectorTools.cli_commands.geo_fuzzy_match.GeoFuzzyMatch`

Bases: <code>[Command](#geo_framework.cli.Command)</code>

A generic utility to link records between two geospatial datasets.

This script solves the common challenge of joining two geospatial datasets that
lack a shared, unique identifier. It identifies the best match for each record
in an "auxiliary" dataset by evaluating its spatial proximity and name similarity
against records in a "master" dataset.

The matching algorithm is a multi-stage process that combines spatial and
textual analysis to identify high-quality matches:

1.  **Spatial Index Construction:** The script builds an in-memory R-tree spatial
    index from the coordinates of all records in the master file. This data
    structure enables computationally efficient geographic queries.

2.  **Candidate Search (Spatial Filter):** For each auxiliary record, the script
    queries the spatial index to identify a small subset of candidate matches
    from the master file. This search is limited to records within a configured
    spatial radius (e.g., 150 meters), significantly reducing the number of
    name comparisons required.

3.  **Text Normalization:** To ensure accurate comparisons, all names from both
    datasets are processed through a normalization pipeline. This involves
    Unicode normalization (to resolve accents and special characters like ‘ vs. ’),
    removal of punctuation, and the stripping of configurable 'noise words.'

4.  **Configurable Text Scoring:** The script calculates a name similarity score
    using a configurable strategy. The recommended 'harmonic_partial' mode
    combines an overall similarity metric (`token_sort_ratio`) with a core
    substring match metric (`partial_ratio`) to produce a score that is robust
    to both minor typos and variations in naming specificity.

5.  **Piecewise Quality Scoring:** The script translates both the raw name score
    and the raw distance (in meters) into normalized quality scores (0-100) using
    configurable, piecewise linear functions. This allows for the modeling of
    non-linear relationships, such as creating a "dead zone" where very close
    points receive a maximum score or a steep "falloff" for poor name matches.

6.  **Final Combined Score & Match Decision:** A final, holistic match score is
    calculated by combining the name and distance quality scores using a
    harmonic mean. This method strongly penalizes imbalance, ensuring a
    candidate must score highly on BOTH proximity and name similarity to qualify.
    A candidate is considered a definitive match only if this final combined
    score is above a configured threshold.

<details class="usage" open markdown="1">
<summary>Usage</summary>

This utility is designed to be run as a command-line tool which can be integrated
into a data pipeline. It consumes two CSV files and a YAML configuration file,
and produces an enrichment CSV containing the matched data.

</details>

<details class="input-file-requirements" open markdown="1">
<summary>Input File Requirements</summary>

- --master: A CSV file for the master dataset. Must contain at least the
  following columns as defined in the config: a unique ID,
  a name, 'lon', and 'lat'.
- --auxiliary: A CSV file for the auxiliary dataset. Must contain at least
  a name, 'lon', and 'lat', as well as any data columns to be merged.

</details>

<details class="example-usage" open markdown="1">
<summary>Example Usage</summary>

python geo_fuzzy.py             --master /path/to/restaurants.csv             --auxiliary /path/to/health_ratings.csv             --config /path/to/match_config.yml             --output /path/to/matched_scores.csv

</details>

**Functions:**

Name | Description
---- | -----------
[`add_arguments`](#GeoVectorTools.cli_commands.geo_fuzzy_match.GeoFuzzyMatch.add_arguments) | Register the operation-specific arguments.
[`execute`](#GeoVectorTools.cli_commands.geo_fuzzy_match.GeoFuzzyMatch.execute) | Execute the operation and propagate its original failure status.

###### `GeoVectorTools.cli_commands.geo_fuzzy_match.GeoFuzzyMatch.add_arguments`

```python
add_arguments(parser: argparse.ArgumentParser) -> None
```

Register the operation-specific arguments.

###### `GeoVectorTools.cli_commands.geo_fuzzy_match.GeoFuzzyMatch.execute`

```python
execute() -> None
```

Execute the operation and propagate its original failure status.

#### `GeoVectorTools.cli_commands.gpkg_calc`

CLI adapter for gpkg_calc.

**Classes:**

Name | Description
---- | -----------
[`GpkgCalc`](#GeoVectorTools.cli_commands.gpkg_calc.GpkgCalc) | Calculate a named derived column in a GeoPackage layer.

##### `GeoVectorTools.cli_commands.gpkg_calc.GpkgCalc`

Bases: <code>[Command](#geo_framework.cli.Command)</code>

Calculate a named derived column in a GeoPackage layer.

<details class="example" open markdown="1">
<summary>Example</summary>

geo-vector gpkg_calc input.gpkg output.gpkg         --layer rivers         --column weight         --calc catchment_strahler

</details>

The input GeoPackage is copied to the output first, then only the requested
layer is modified. Other layers, indexes, metadata, and attributes are preserved.

GeoPackage writes are performed through GDAL/OGR rather than Python's raw
``sqlite3`` connection. A spatially indexed GeoPackage may contain triggers
that call GeoPackage spatial functions such as ``ST_IsEmpty``; those functions
are registered by the GDAL GeoPackage driver but are not available in a plain
Python SQLite connection.

Calculators:
- catchment_strahler - Cartographic river weight from catchment area and Strahler order

**Functions:**

Name | Description
---- | -----------
[`add_arguments`](#GeoVectorTools.cli_commands.gpkg_calc.GpkgCalc.add_arguments) | Register the operation-specific arguments.
[`execute`](#GeoVectorTools.cli_commands.gpkg_calc.GpkgCalc.execute) | Execute the operation and propagate its original failure status.

###### `GeoVectorTools.cli_commands.gpkg_calc.GpkgCalc.add_arguments`

```python
add_arguments(parser: argparse.ArgumentParser) -> None
```

Register the operation-specific arguments.

###### `GeoVectorTools.cli_commands.gpkg_calc.GpkgCalc.execute`

```python
execute() -> None
```

Execute the operation and propagate its original failure status.

#### `GeoVectorTools.cli_commands.import_wikipedia`

CLI adapter for import_wikipedia.

**Classes:**

Name | Description
---- | -----------
[`ImportWikipedia`](#GeoVectorTools.cli_commands.import_wikipedia.ImportWikipedia) | One-time, offline migration of the schema-v2 Wikipedia JSON cache to SQLite.

##### `GeoVectorTools.cli_commands.import_wikipedia.ImportWikipedia`

Bases: <code>[Command](#geo_framework.cli.Command)</code>

One-time, offline migration of the schema-v2 Wikipedia JSON cache to SQLite.

The JSON source is never modified. The requested destination must not exist.
The database is published only after exhaustive round-trip and index verification.
This is a migration tool, NOT a JSON compatibility layer for runtime consumers.

**Functions:**

Name | Description
---- | -----------
[`add_arguments`](#GeoVectorTools.cli_commands.import_wikipedia.ImportWikipedia.add_arguments) | Register the operation-specific arguments.
[`execute`](#GeoVectorTools.cli_commands.import_wikipedia.ImportWikipedia.execute) | Execute the operation and propagate its original failure status.

###### `GeoVectorTools.cli_commands.import_wikipedia.ImportWikipedia.add_arguments`

```python
add_arguments(parser: argparse.ArgumentParser) -> None
```

Register the operation-specific arguments.

###### `GeoVectorTools.cli_commands.import_wikipedia.ImportWikipedia.execute`

```python
execute() -> None
```

Execute the operation and propagate its original failure status.

#### `GeoVectorTools.cli_commands.lake_synthetic_depth`

CLI adapter for lake_synthetic_depth.

**Classes:**

Name | Description
---- | -----------
[`LakeSyntheticDepth`](#GeoVectorTools.cli_commands.lake_synthetic_depth.LakeSyntheticDepth) | Generate illustrative lake and river depths from mapped water polygons.

##### `GeoVectorTools.cli_commands.lake_synthetic_depth.LakeSyntheticDepth`

Bases: <code>[Command](#geo_framework.cli.Command)</code>

Generate illustrative lake and river depths from mapped water polygons.

Create a synthetic bathymetry raster when measured depth data is unavailable.
Lake depths increase smoothly away from shore, with lake size and estimated
shoreline slope influencing the deepest water. Choose a curved basin or a
broad, flat-bottomed basin to control the resulting underwater shape.

The output is suitable for shaded or colorized cartographic water rendering,
not navigation, hydrologic modeling, or measured bathymetry. Rivers receive
a constant synthetic depth.

<details class="technical" open markdown="1">
<summary>Technical</summary>

Lake basins use a normalized Poisson solution on each entire source
polygon before clipping to the output DEM extent. A cap limits estimated
maximum depth. Output is a DEM-aligned float32 GeoTIFF with NoData on land.
Requires NumPy, SciPy, Rasterio, Fiona, Shapely, and PyProj.

</details>

**Functions:**

Name | Description
---- | -----------
[`add_arguments`](#GeoVectorTools.cli_commands.lake_synthetic_depth.LakeSyntheticDepth.add_arguments) | Register the operation-specific arguments.
[`execute`](#GeoVectorTools.cli_commands.lake_synthetic_depth.LakeSyntheticDepth.execute) | Execute the operation and propagate its original failure status.

###### `GeoVectorTools.cli_commands.lake_synthetic_depth.LakeSyntheticDepth.add_arguments`

```python
add_arguments(parser: argparse.ArgumentParser) -> None
```

Register the operation-specific arguments.

###### `GeoVectorTools.cli_commands.lake_synthetic_depth.LakeSyntheticDepth.execute`

```python
execute() -> None
```

Execute the operation and propagate its original failure status.

#### `GeoVectorTools.cli_commands.lakeshore_slope`

CLI adapter for lakeshore_slope.

**Classes:**

Name | Description
---- | -----------
[`LakeshoreSlope`](#GeoVectorTools.cli_commands.lakeshore_slope.LakeshoreSlope) | Estimate shoreline slope for each lake polygon in a GeoPackage and output in a CSV.

##### `GeoVectorTools.cli_commands.lakeshore_slope.LakeshoreSlope`

Bases: <code>[Command](#geo_framework.cli.Command)</code>

Estimate shoreline slope for each lake polygon in a GeoPackage and output in a CSV.

Read water polygons from a GeoPackage and sample a DEM-aligned slope raster
whose cell values are **degrees**. Sample points are taken
outside each polygon, approximately normal to its exterior shoreline.

Write a CSV keyed by each GeoPackage feature ID (``fid``).
An empty input layer produces a header-only CSV. Existing CLI flags and CSV
columns are retained, including legacy fields that no longer describe rings.
Potential cleanup:

Item    Cleanup
ring_pixel_count        Rename to sample_positions_in_raster
--outer-m       Remove
--debug-gpkg    Remove
--inner-m       Keep; it controls the landward offset

**Functions:**

Name | Description
---- | -----------
[`add_arguments`](#GeoVectorTools.cli_commands.lakeshore_slope.LakeshoreSlope.add_arguments) | Register the operation-specific arguments.
[`execute`](#GeoVectorTools.cli_commands.lakeshore_slope.LakeshoreSlope.execute) | Execute the operation and propagate its original failure status.

###### `GeoVectorTools.cli_commands.lakeshore_slope.LakeshoreSlope.add_arguments`

```python
add_arguments(parser: argparse.ArgumentParser) -> None
```

Register the operation-specific arguments.

###### `GeoVectorTools.cli_commands.lakeshore_slope.LakeshoreSlope.execute`

```python
execute() -> None
```

Execute the operation and propagate its original failure status.

#### `GeoVectorTools.cli_commands.match_wikipedia`

CLI adapter for match_wikipedia.

**Classes:**

Name | Description
---- | -----------
[`MatchWikipedia`](#GeoVectorTools.cli_commands.match_wikipedia.MatchWikipedia) | Validate cached Wikipedia/Wikidata lookups and build trusted output.

##### `GeoVectorTools.cli_commands.match_wikipedia.MatchWikipedia`

Bases: <code>[Command](#geo_framework.cli.Command)</code>

Validate cached Wikipedia/Wikidata lookups and build trusted output.

This utility performs no HTTP requests and never modifies either cache.

<details class="inputs" open markdown="1">
<summary>Inputs</summary>

- Feature CSV.
- Wikipedia/Wikidata metadata cache.
- wiki_categories.json containing P31 labels and recursive P279 parents.
- Category-specific validation YAML.

</details>

<details class="outputs" open markdown="1">
<summary>Outputs</summary>

- *_wikipedia_enrich.csv: ACCEPT rows only; safe for unconditional
  downstream use.
- *_wikipedia_diagnostics.csv: Every attempted row with full
  validation context.
- *_wikipedia_validated.tsv: ACCEPT rows with the full resolved
  Wikipedia record plus OSM/validation provenance; includes
  normalized summary plus summary_descriptive with item-name
  and common placename boilerplate removed for text analysis.

</details>

**Functions:**

Name | Description
---- | -----------
[`add_arguments`](#GeoVectorTools.cli_commands.match_wikipedia.MatchWikipedia.add_arguments) | Register the operation-specific arguments.
[`execute`](#GeoVectorTools.cli_commands.match_wikipedia.MatchWikipedia.execute) | Execute the operation and propagate its original failure status.

###### `GeoVectorTools.cli_commands.match_wikipedia.MatchWikipedia.add_arguments`

```python
add_arguments(parser: argparse.ArgumentParser) -> None
```

Register the operation-specific arguments.

###### `GeoVectorTools.cli_commands.match_wikipedia.MatchWikipedia.execute`

```python
execute() -> None
```

Execute the operation and propagate its original failure status.

#### `GeoVectorTools.cli_commands.osm_gpkg_reclassify`

CLI adapter for osm_gpkg_reclassify.

**Classes:**

Name | Description
---- | -----------
[`OsmGpkgReclassify`](#GeoVectorTools.cli_commands.osm_gpkg_reclassify.OsmGpkgReclassify) | Classify OSM GeoPackage polygons into ordered, named thematic layers.

##### `GeoVectorTools.cli_commands.osm_gpkg_reclassify.OsmGpkgReclassify`

Bases: <code>[Command](#geo_framework.cli.Command)</code>

Classify OSM GeoPackage polygons into ordered, named thematic layers.

Each source feature is inspected once. The first matching class owns it;
area rejection does not fall through to another class. Empty layers are valid.
Original geometry and attributes are preserved; theme_value is added.

**Functions:**

Name | Description
---- | -----------
[`add_arguments`](#GeoVectorTools.cli_commands.osm_gpkg_reclassify.OsmGpkgReclassify.add_arguments) | Register the operation-specific arguments.
[`execute`](#GeoVectorTools.cli_commands.osm_gpkg_reclassify.OsmGpkgReclassify.execute) | Execute the operation and propagate its original failure status.

###### `GeoVectorTools.cli_commands.osm_gpkg_reclassify.OsmGpkgReclassify.add_arguments`

```python
add_arguments(parser: argparse.ArgumentParser) -> None
```

Register the operation-specific arguments.

###### `GeoVectorTools.cli_commands.osm_gpkg_reclassify.OsmGpkgReclassify.execute`

```python
execute() -> None
```

Execute the operation and propagate its original failure status.

#### `GeoVectorTools.cli_commands.osm_to_gpkg`

CLI adapter for osm_to_gpkg.

**Classes:**

Name | Description
---- | -----------
[`OsmToGpkg`](#GeoVectorTools.cli_commands.osm_to_gpkg.OsmToGpkg) | Extract OSM features into one or more validated GeoPackage layers.

##### `GeoVectorTools.cli_commands.osm_to_gpkg.OsmToGpkg`

Bases: <code>[Command](#geo_framework.cli.Command)</code>

Extract OSM features into one or more validated GeoPackage layers.

OSM selection uses repeatable ``--include`` and ``--exclude`` expressions from
``osmium tags-filter``. Polygon-area filtering can exempt features matching
explicit ``--area-exempt-tag KEY=VALUE`` arguments. Exemptions are OR matches.

**Examples:**

High-resolution water extraction::

    geo-vector osm_to_gpkg input.osm.pbf water.gpkg             --layer multipolygons --name water --t-srs EPSG:3857             --include a/natural=water --include a/waterway=riverbank             --include a/landuse=reservoir             --exclude a/intermittent=yes --exclude 'a/seasonal!=no'             --min-area-m2 20000             --area-exempt-tag waterway=riverbank             --area-exempt-tag water=river

Low-resolution profile: bypass OSM extraction while producing the same
downstream layer contract (a valid empty GeoPackage)::

    geo-vector osm_to_gpkg input.osm.pbf water.gpkg             --name water --t-srs EPSG:3857 --empty-layer MultiPolygon

``--empty-layer`` does not read the input OSM path or invoke Osmium/OGR.
It writes a valid GeoPackage containing zero features of the requested
geometry type and CRS; the existing destination is replaced on success.

Requires Osmium and ogr2ogr on PATH for extraction, and Fiona, Shapely and
PyProj for GeoPackage processing. Geometry repair is enabled by default.

**Functions:**

Name | Description
---- | -----------
[`add_arguments`](#GeoVectorTools.cli_commands.osm_to_gpkg.OsmToGpkg.add_arguments) | Register the operation-specific arguments.
[`execute`](#GeoVectorTools.cli_commands.osm_to_gpkg.OsmToGpkg.execute) | Execute the operation and propagate its original failure status.

###### `GeoVectorTools.cli_commands.osm_to_gpkg.OsmToGpkg.add_arguments`

```python
add_arguments(parser: argparse.ArgumentParser) -> None
```

Register the operation-specific arguments.

###### `GeoVectorTools.cli_commands.osm_to_gpkg.OsmToGpkg.execute`

```python
execute() -> None
```

Execute the operation and propagate its original failure status.

#### `GeoVectorTools.cli_commands.publish_osm`

CLI adapter for publish_osm.

**Classes:**

Name | Description
---- | -----------
[`PublishOsm`](#GeoVectorTools.cli_commands.publish_osm.PublishOsm) | Publishes a classified OSM file to a PostGIS database using osm2pgsql.

##### `GeoVectorTools.cli_commands.publish_osm.PublishOsm`

Bases: <code>[Command](#geo_framework.cli.Command)</code>

Publishes a classified OSM file to a PostGIS database using osm2pgsql.

This script acts as a safe and robust wrapper around the `osm2pgsql` command-line
tool. It is designed to be called from an automated build system.

**Functions:**

Name | Description
---- | -----------
[`add_arguments`](#GeoVectorTools.cli_commands.publish_osm.PublishOsm.add_arguments) | Register the operation-specific arguments.
[`execute`](#GeoVectorTools.cli_commands.publish_osm.PublishOsm.execute) | Execute the operation and propagate its original failure status.

###### `GeoVectorTools.cli_commands.publish_osm.PublishOsm.add_arguments`

```python
add_arguments(parser: argparse.ArgumentParser) -> None
```

Register the operation-specific arguments.

###### `GeoVectorTools.cli_commands.publish_osm.PublishOsm.execute`

```python
execute() -> None
```

Execute the operation and propagate its original failure status.

#### `GeoVectorTools.cli_commands.render_lake_depth`

CLI adapter for render_lake_depth.

**Classes:**

Name | Description
---- | -----------
[`RenderLakeDepth`](#GeoVectorTools.cli_commands.render_lake_depth.RenderLakeDepth) | Render synthetic lake depths as shaded, transparent water colors.

##### `GeoVectorTools.cli_commands.render_lake_depth.RenderLakeDepth`

Bases: <code>[Command](#geo_framework.cli.Command)</code>

Render synthetic lake depths as shaded, transparent water colors.

Turn a synthetic bathymetry raster into an RGBA map layer. Configure the
shallow and deep colors, their transition through the water column, and
opacity to create subtle or dramatic lake-depth effects. Optional shoreline
feathering softens lake edges; separate river styling keeps narrow waterways
legible at map scale.

This is cartographic styling of synthetic depth, not measured bathymetry.
The input depth raster can be reused with different colors and settings
without regenerating the underlying lake basins.

<details class="technical" open markdown="1">
<summary>Technical</summary>

Depth maps to an RGB/alpha gradient using a power curve. NoData and
non-water pixels are transparent. The output is a georeferenced RGBA
GeoTIFF processed in blocks.

</details>

**Functions:**

Name | Description
---- | -----------
[`add_arguments`](#GeoVectorTools.cli_commands.render_lake_depth.RenderLakeDepth.add_arguments) | Register the operation-specific arguments.
[`execute`](#GeoVectorTools.cli_commands.render_lake_depth.RenderLakeDepth.execute) | Execute the operation and propagate its original failure status.

###### `GeoVectorTools.cli_commands.render_lake_depth.RenderLakeDepth.add_arguments`

```python
add_arguments(parser: argparse.ArgumentParser) -> None
```

Register the operation-specific arguments.

###### `GeoVectorTools.cli_commands.render_lake_depth.RenderLakeDepth.execute`

```python
execute() -> None
```

Execute the operation and propagate its original failure status.

#### `GeoVectorTools.cli_commands.river_rasterize`

CLI adapter for river_rasterize.

**Classes:**

Name | Description
---- | -----------
[`RiverRasterize`](#GeoVectorTools.cli_commands.river_rasterize.RiverRasterize) | Rasterize weighted river centerlines onto the exact grid of a reference raster.

##### `GeoVectorTools.cli_commands.river_rasterize.RiverRasterize`

Bases: <code>[Command](#geo_framework.cli.Command)</code>

Rasterize weighted river centerlines onto the exact grid of a reference raster.

Each river reach is assigned a geographic width by linearly scaling a numeric
weight field, buffered by half that width, and rasterized as a binary mask.

The output exactly matches the reference raster's CRS, transform, extent, width,
and height. River pixels are 1 by default. Unused pixels are explicitly written
as 0, and 0 is also the default NoData value.

Example:

    river_rasterize.py         data/shapefiles/hydroshed/uswest_rivers.gpkg         build/Sedona/interim/Sedona_EVT_classes.tif         build/Sedona/interim/Sedona_river_mask.tif         --min-weight 20         --min-width-m 10         --max-width-m 250         --exclude-mask data/shapefiles/hydroshed/dry_basins.gpkg

Default weight mapping:

    weight 0.05 -> --min-width-m
    weight 600  -> --max-width-m

Widths are in metres, not pixels. The reference raster must therefore use a
projected CRS with metre units, such as EPSG:3857.

One or more ``--exclude-mask`` vector files may be supplied. Their polygon
geometries are unioned and removed from buffered river geometry before
rasterization, so excluded areas remain background/NoData.

**Functions:**

Name | Description
---- | -----------
[`add_arguments`](#GeoVectorTools.cli_commands.river_rasterize.RiverRasterize.add_arguments) | Register the operation-specific arguments.
[`execute`](#GeoVectorTools.cli_commands.river_rasterize.RiverRasterize.execute) | Execute the operation and propagate its original failure status.

###### `GeoVectorTools.cli_commands.river_rasterize.RiverRasterize.add_arguments`

```python
add_arguments(parser: argparse.ArgumentParser) -> None
```

Register the operation-specific arguments.

###### `GeoVectorTools.cli_commands.river_rasterize.RiverRasterize.execute`

```python
execute() -> None
```

Execute the operation and propagate its original failure status.

#### `GeoVectorTools.cli_commands.spatial_match`

CLI adapter for spatial_match.

**Classes:**

Name | Description
---- | -----------
[`SpatialMatch`](#GeoVectorTools.cli_commands.spatial_match.SpatialMatch) | Command-line entry point for generic spatial matching.

##### `GeoVectorTools.cli_commands.spatial_match.SpatialMatch`

Bases: <code>[Command](#geo_framework.cli.Command)</code>

Command-line entry point for generic spatial matching.
Given two lists of points, match the external points to feature points using a spatial join
and fuzzy text matching.

**Functions:**

Name | Description
---- | -----------
[`add_arguments`](#GeoVectorTools.cli_commands.spatial_match.SpatialMatch.add_arguments) | Register the operation-specific arguments.
[`execute`](#GeoVectorTools.cli_commands.spatial_match.SpatialMatch.execute) | Execute the operation and propagate its original failure status.

###### `GeoVectorTools.cli_commands.spatial_match.SpatialMatch.add_arguments`

```python
add_arguments(parser: argparse.ArgumentParser) -> None
```

Register the operation-specific arguments.

###### `GeoVectorTools.cli_commands.spatial_match.SpatialMatch.execute`

```python
execute() -> None
```

Execute the operation and propagate its original failure status.

#### `GeoVectorTools.cli_commands.validate_elevation`

CLI adapter for validate_elevation.

**Classes:**

Name | Description
---- | -----------
[`ValidateElevation`](#GeoVectorTools.cli_commands.validate_elevation.ValidateElevation) | Validate PostGIS OSM peak elevations against a DEM, with resumable batch commits.

##### `GeoVectorTools.cli_commands.validate_elevation.ValidateElevation`

Bases: <code>[Command](#geo_framework.cli.Command)</code>

Validate PostGIS OSM peak elevations against a DEM, with resumable batch commits.

The OSM peaks view reads tags -> 'ele', so corrections update that hstore key.
The first observed original is retained in planet_osm_point.osm_ele (if NULL).
Run after OSM import and before publication/extraction.

**Functions:**

Name | Description
---- | -----------
[`add_arguments`](#GeoVectorTools.cli_commands.validate_elevation.ValidateElevation.add_arguments) | Register the operation-specific arguments.
[`execute`](#GeoVectorTools.cli_commands.validate_elevation.ValidateElevation.execute) | Execute the operation and propagate its original failure status.

###### `GeoVectorTools.cli_commands.validate_elevation.ValidateElevation.add_arguments`

```python
add_arguments(parser: argparse.ArgumentParser) -> None
```

Register the operation-specific arguments.

###### `GeoVectorTools.cli_commands.validate_elevation.ValidateElevation.execute`

```python
execute() -> None
```

Execute the operation and propagate its original failure status.

#### `GeoVectorTools.cli_commands.wiki_categories`

CLI adapter for wiki_categories.

**Classes:**

Name | Description
---- | -----------
[`WikiCategories`](#GeoVectorTools.cli_commands.wiki_categories.WikiCategories) | Build and incrementally update a local Wikidata category cache.

##### `GeoVectorTools.cli_commands.wiki_categories.WikiCategories`

Bases: <code>[Command](#geo_framework.cli.Command)</code>

Build and incrementally update a local Wikidata category cache.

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
documented domain state.

**Functions:**

Name | Description
---- | -----------
[`add_arguments`](#GeoVectorTools.cli_commands.wiki_categories.WikiCategories.add_arguments) | Register the operation-specific arguments.
[`execute`](#GeoVectorTools.cli_commands.wiki_categories.WikiCategories.execute) | Execute the operation and propagate its original failure status.

###### `GeoVectorTools.cli_commands.wiki_categories.WikiCategories.add_arguments`

```python
add_arguments(parser: argparse.ArgumentParser) -> None
```

Register the operation-specific arguments.

###### `GeoVectorTools.cli_commands.wiki_categories.WikiCategories.execute`

```python
execute() -> None
```

Execute the operation and propagate its original failure status.

### `GeoVectorTools.commands`

Register vector commands without loading processing dependencies.

**Functions:**

Name | Description
---- | -----------
[`main`](#GeoVectorTools.commands.main) | Dispatch a vector command and return its process exit status.

#### `GeoVectorTools.commands.main`

```python
main(argv: Sequence[str] | None = None) -> int
```

Dispatch a vector command and return its process exit status.

### `GeoVectorTools.compare_rankings`

Compares two scoring/ranking CSV files to analyze the impact of model changes.

This script is designed to help evaluate the effect of adding new features or
changing coefficients in a scoring model. It produces a new CSV file that
highlights the items whose ranks changed the most, allowing for focused
human evaluation of the model's behavior.

**Functions:**

Name | Description
---- | -----------
[`main`](#GeoVectorTools.compare_rankings.main) | Main script execution.

#### `GeoVectorTools.compare_rankings.main`

```python
main() -> None
```

Main script execution.

### `GeoVectorTools.dem_raster`

Shared DEM sampling, relief calculations, and CSV parsing helpers.

This module supports  ``validate_elevation`` and
``calculate_local_relief`` command-line utilities.

**Classes:**

Name | Description
---- | -----------
[`DemRaster`](#GeoVectorTools.dem_raster.DemRaster) | Open a DEM once and provide reusable coordinate-based sampling.
[`DemSample`](#GeoVectorTools.dem_raster.DemSample) | Result of sampling one coordinate from a DEM.
[`LocalReliefMeasurement`](#GeoVectorTools.dem_raster.LocalReliefMeasurement) | Local-relief result for one annulus.
[`ReliefRing`](#GeoVectorTools.dem_raster.ReliefRing) | Annulus used to measure surrounding terrain.

**Functions:**

Name | Description
---- | -----------
[`count_csv_rows`](#GeoVectorTools.dem_raster.count_csv_rows) | Return the number of data rows in a CSV, excluding the header.
[`format_elevation`](#GeoVectorTools.dem_raster.format_elevation) | Format a DEM-derived elevation in whole meters.
[`iter_rows`](#GeoVectorTools.dem_raster.iter_rows) | Yield CSV rows, stopping after ``limit`` rows when specified.
[`parse_coordinate`](#GeoVectorTools.dem_raster.parse_coordinate) | Parse one coordinate value.
[`parse_elevation`](#GeoVectorTools.dem_raster.parse_elevation) | Parse an optional elevation, treating an empty value as missing.
[`require_columns`](#GeoVectorTools.dem_raster.require_columns) | Validate that a CSV contains all required columns.

#### `GeoVectorTools.dem_raster.DemRaster`

```python
DemRaster(dem_path: Path) -> None
```

Open a DEM once and provide reusable coordinate-based sampling.

The class owns the Rasterio dataset and WGS84/DEM coordinate transformers.
Point sampling and local-relief window sampling share the same raster setup,
extent checks, CRS handling, and NoData rules.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`dem_path` | <code>[Path](#pathlib.Path)</code> | Path to the DEM raster. | *required*

**Raises:**

Type | Description
---- | -----------
<code>[ValueError](#ValueError)</code> | If the DEM has no CRS.

**Functions:**

Name | Description
---- | -----------
[`local_relief`](#GeoVectorTools.dem_raster.DemRaster.local_relief) | Measure summit relief above median surrounding terrain.
[`sample_lat_lon`](#GeoVectorTools.dem_raster.DemRaster.sample_lat_lon) | Sample the DEM at a WGS84 latitude/longitude coordinate.
[`sample_xy`](#GeoVectorTools.dem_raster.DemRaster.sample_xy) | Sample the DEM in raster coordinates.
[`transform`](#GeoVectorTools.dem_raster.DemRaster.transform) | Transform WGS84 longitude/latitude into the DEM CRS.

**Attributes:**

Name | Type | Description
---- | ---- | -----------
[`dataset`](#GeoVectorTools.dem_raster.DemRaster.dataset) | <code>[DatasetReader](#rasterio.io.DatasetReader)</code> | Return the open Rasterio dataset.

##### `GeoVectorTools.dem_raster.DemRaster.dataset`

```python
dataset: DatasetReader
```

Return the open Rasterio dataset.

**Raises:**

Type | Description
---- | -----------
<code>[RuntimeError](#RuntimeError)</code> | If the DEM is not open inside a context manager.

##### `GeoVectorTools.dem_raster.DemRaster.local_relief`

```python
local_relief(lat: float, lon: float, rings: tuple[ReliefRing, ...], minimum_valid_fraction: float) -> tuple[DemSample, tuple[LocalReliefMeasurement, ...]]
```

Measure summit relief above median surrounding terrain.

The DEM is read once using a window large enough for the largest requested
annulus. Each ring then reuses that window. The summit itself is excluded
by the inner radius, preventing a narrow butte or monolith from raising its
own surrounding-terrain median.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`lat` | <code>[float](#float)</code> | Feature latitude in decimal degrees. | *required*
`lon` | <code>[float](#float)</code> | Feature longitude in decimal degrees. | *required*
`rings` | <code>[tuple](#tuple)[[ReliefRing](#GeoVectorTools.dem_raster.ReliefRing), ...]</code> | One or more annuli to measure. | *required*
`minimum_valid_fraction` | <code>[float](#float)</code> | Minimum fraction of annulus cells that must contain valid DEM values. Rings below this threshold return no relief measurement. | *required*

**Returns:**

Type | Description
---- | -----------
<code>[DemSample](#GeoVectorTools.dem_raster.DemSample)</code> | A tuple containing the summit DEM sample and one measurement per ring.
<code>[tuple](#tuple)[[LocalReliefMeasurement](#GeoVectorTools.dem_raster.LocalReliefMeasurement), ...]</code> | If the summit is outside the DEM or is NoData, all relief values are
<code>[tuple](#tuple)[[DemSample](#GeoVectorTools.dem_raster.DemSample), [tuple](#tuple)[[LocalReliefMeasurement](#GeoVectorTools.dem_raster.LocalReliefMeasurement), ...]]</code> | ``None``.

##### `GeoVectorTools.dem_raster.DemRaster.sample_lat_lon`

```python
sample_lat_lon(lat: float, lon: float) -> DemSample
```

Sample the DEM at a WGS84 latitude/longitude coordinate.

##### `GeoVectorTools.dem_raster.DemRaster.sample_xy`

```python
sample_xy(x: float, y: float) -> DemSample
```

Sample the DEM in raster coordinates.

##### `GeoVectorTools.dem_raster.DemRaster.transform`

```python
transform(lon: float, lat: float) -> tuple[float, float]
```

Transform WGS84 longitude/latitude into the DEM CRS.

#### `GeoVectorTools.dem_raster.DemSample`

```python
DemSample(in_extent: bool, elevation: float | None) -> None
```

Result of sampling one coordinate from a DEM.

**Attributes:**

Name | Type | Description
---- | ---- | -----------
[`in_extent`](#GeoVectorTools.dem_raster.DemSample.in_extent) | <code>[bool](#bool)</code> | Whether the coordinate lies inside the DEM raster extent.
[`elevation`](#GeoVectorTools.dem_raster.DemSample.elevation) | <code>[float](#float) \| None</code> | DEM elevation in raster units, or ``None`` for NoData.

#### `GeoVectorTools.dem_raster.LocalReliefMeasurement`

```python
LocalReliefMeasurement(ring: ReliefRing, median_elevation: float | None, p25_elevation: float | None, median_relief_m: float | None, p25_relief_m: float | None, valid_fraction: float) -> None
```

Local-relief result for one annulus.

**Attributes:**

Name | Type | Description
---- | ---- | -----------
[`ring`](#GeoVectorTools.dem_raster.LocalReliefMeasurement.ring) | <code>[ReliefRing](#GeoVectorTools.dem_raster.ReliefRing)</code> | Annulus used for the measurement.
[`median_elevation`](#GeoVectorTools.dem_raster.LocalReliefMeasurement.median_elevation) | <code>[float](#float) \| None</code> | Median valid DEM elevation in the annulus.
[`p25_elevation`](#GeoVectorTools.dem_raster.LocalReliefMeasurement.p25_elevation) | <code>[float](#float) \| None</code> | 25th-percentile valid DEM elevation in the annulus.
[`median_relief_m`](#GeoVectorTools.dem_raster.LocalReliefMeasurement.median_relief_m) | <code>[float](#float) \| None</code> | Summit DEM elevation minus annulus median elevation.
[`p25_relief_m`](#GeoVectorTools.dem_raster.LocalReliefMeasurement.p25_relief_m) | <code>[float](#float) \| None</code> | Summit DEM elevation minus annulus 25th-percentile elevation.
[`valid_fraction`](#GeoVectorTools.dem_raster.LocalReliefMeasurement.valid_fraction) | <code>[float](#float)</code> | Fraction of annulus cells containing valid DEM data.

#### `GeoVectorTools.dem_raster.ReliefRing`

```python
ReliefRing(inner_radius_m: float, outer_radius_m: float) -> None
```

Annulus used to measure surrounding terrain.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`inner_radius_m` | <code>[float](#float)</code> | Radius excluded around the feature, in meters. | *required*
`outer_radius_m` | <code>[float](#float)</code> | Outer radius of the surrounding terrain sample, in meters. | *required*

**Attributes:**

Name | Type | Description
---- | ---- | -----------
[`output_suffix`](#GeoVectorTools.dem_raster.ReliefRing.output_suffix) | <code>[str](#str)</code> | Return a stable suffix suitable for an output CSV column name.

##### `GeoVectorTools.dem_raster.ReliefRing.output_suffix`

```python
output_suffix: str
```

Return a stable suffix suitable for an output CSV column name.

#### `GeoVectorTools.dem_raster.count_csv_rows`

```python
count_csv_rows(csv_path: Path) -> int
```

Return the number of data rows in a CSV, excluding the header.

#### `GeoVectorTools.dem_raster.format_elevation`

```python
format_elevation(elevation: float) -> str
```

Format a DEM-derived elevation in whole meters.

#### `GeoVectorTools.dem_raster.iter_rows`

```python
iter_rows(reader: csv.DictReader, limit: int | None) -> Iterator[dict[str, str]]
```

Yield CSV rows, stopping after ``limit`` rows when specified.

#### `GeoVectorTools.dem_raster.parse_coordinate`

```python
parse_coordinate(row: dict[str, str], column: str, row_number: int) -> float
```

Parse one coordinate value.

#### `GeoVectorTools.dem_raster.parse_elevation`

```python
parse_elevation(row: dict[str, str], column: str, row_number: int) -> float | None
```

Parse an optional elevation, treating an empty value as missing.

#### `GeoVectorTools.dem_raster.require_columns`

```python
require_columns(fieldnames: list[str], required_columns: tuple[str, ...]) -> None
```

Validate that a CSV contains all required columns.

### `GeoVectorTools.duplicate_score`

Create a per-category enrichment CSV counting repeated single-token names.

The input is one ranking population (for example, USWest geology). Counts
are case-insensitive, include the feature itself, and are calculated only
across single-token names. Multiword and empty names are omitted from output.

<details class="example" open markdown="1">
<summary>Example</summary>

duplicate-score         --input build/uswest/interim/uswest_geology_base_features.csv         --id-column osm_id         --output data/external/uswest_geology_duplicate_score_enrich.csv         --verbose

</details>

**Functions:**

Name | Description
---- | -----------
[`add_cli_arguments`](#GeoVectorTools.duplicate_score.add_cli_arguments) | Register operation-specific command-line arguments.
[`canonical_single_token`](#GeoVectorTools.duplicate_score.canonical_single_token) | Return normalized one-word name, or None for missing/multiword names.
[`execute_cli`](#GeoVectorTools.duplicate_score.execute_cli) | Execute the operation with parsed arguments and return its original status.

#### `GeoVectorTools.duplicate_score.add_cli_arguments`

```python
add_cli_arguments(parser: argparse.ArgumentParser) -> None
```

Register operation-specific command-line arguments.

#### `GeoVectorTools.duplicate_score.canonical_single_token`

```python
canonical_single_token(value: str | None) -> str | None
```

Return normalized one-word name, or None for missing/multiword names.

#### `GeoVectorTools.duplicate_score.execute_cli`

```python
execute_cli(args: argparse.Namespace) -> int | None
```

Execute the operation with parsed arguments and return its original status.

### `GeoVectorTools.elevation_fuzzy_match`

A utility to match records based on name and elevation similarity.

This script enriches an auxiliary dataset (e.g., a list of peaks with prominence)
by finding the best-matching record from a master dataset (e.g., OSM data)
and adding its unique identifier.

The matching algorithm is designed for datasets that lack geographic coordinates
in the auxiliary file but share a common numeric attribute, like elevation.

The process is as follows:

1.  **Configuration Loading:** The script is driven by a declarative YAML
    configuration file that defines column names, matching thresholds, and
    text cleaning rules. This separates the "what" from the "how"
    (Principle 1.1.4).

2.  **Master Data Indexing:** To avoid repeatedly scanning the master file, the
    script builds an in-memory dictionary. This index groups all master records
    by their normalized name, enabling instant lookup of all potential candidates.

3.  **Candidate Matching Loop:** For each record in the auxiliary file, the script:
    a.  Finds all master records with the same normalized name using the index.
    b.  Scores the name similarity between the *original* auxiliary record name
        and each candidate's *original* name using the high-performance
        `rapidfuzz` library.
    c.  Filters out candidates that fall below a configured name similarity
        threshold.
    d.  Calculates the elevation difference between the auxiliary record and
        the remaining candidates, filtering out any that exceed a configured
        percentage tolerance.

4.  **Best Match Selection:** From the final, valid candidates for an auxiliary
    record, the one with the smallest absolute elevation difference is selected
    as the definitive match.

5.  **Deduplication:** To ensure a clean one-to-one mapping, the script performs
    a final deduplication pass. If multiple auxiliary records match the same
    master record, only the one with the highest name similarity score is kept.

6.  **Output Generation:** The script produces a new CSV file containing all
    the original data from the auxiliary file, now enriched with the matched
    `osm_id`.

<details class="usage" open markdown="1">
<summary>Usage</summary>

This utility is designed to be run as a command-line tool.

</details>

<details class="example-usage" open markdown="1">
<summary>Example Usage</summary>

python elevation_fuzzy_match.py \
    --master /path/to/osm_peaks.csv \
    --auxiliary /path/to/peak_prominence.csv \
    --config /path/to/elevation_match_config.yml \
    --output /path/to/prominence_with_osm_ids.csv

</details>

**Functions:**

Name | Description
---- | -----------
[`build_master_lookup`](#GeoVectorTools.elevation_fuzzy_match.build_master_lookup) | Builds an in-memory lookup dictionary from the master DataFrame.
[`clean_text`](#GeoVectorTools.elevation_fuzzy_match.clean_text) | Performs robust text normalization for accurate name matching.
[`main`](#GeoVectorTools.elevation_fuzzy_match.main) | Orchestration layer: Handles I/O, config, and calls the main pipeline.

#### `GeoVectorTools.elevation_fuzzy_match.build_master_lookup`

```python
build_master_lookup(df: pd.DataFrame, name_col: str, ele_col: str, id_col: str) -> Dict[str, List[Dict]]
```

Builds an in-memory lookup dictionary from the master DataFrame.

This pre-processing step is critical for performance, as it allows for
O(1) lookup of candidates by name, avoiding a full table scan for each
auxiliary record.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`df` | <code>[DataFrame](#pandas.DataFrame)</code> | The master data. | *required*
`name_col` | <code>[str](#str)</code> | The column name for the feature's name. | *required*
`ele_col` | <code>[str](#str)</code> | The column name for the feature's elevation. | *required*
`id_col` | <code>[str](#str)</code> | The column name for the feature's unique ID. | *required*

**Returns:**

Type | Description
---- | -----------
<code>[Dict](#typing.Dict)[[str](#str), [List](#typing.List)[[Dict](#typing.Dict)]]</code> | A dictionary where keys are cleaned names and values are lists of
<code>[Dict](#typing.Dict)[[str](#str), [List](#typing.List)[[Dict](#typing.Dict)]]</code> | candidate records, each with its elevation, ID, and original name.

#### `GeoVectorTools.elevation_fuzzy_match.clean_text`

```python
clean_text(text: Any, noise_pattern: re.Pattern = None) -> str
```

Performs robust text normalization for accurate name matching.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`text` | <code>[Any](#typing.Any)</code> | The input text to clean. | *required*
`noise_pattern` | <code>[Pattern](#re.Pattern)</code> | A pre-compiled regex pattern for removing noise words. | <code>None</code>

**Returns:**

Name | Type | Description
---- | ---- | -----------
`str` | <code>[str](#str)</code> | The normalized and cleaned text.

#### `GeoVectorTools.elevation_fuzzy_match.main`

```python
main() -> None
```

Orchestration layer: Handles I/O, config, and calls the main pipeline.

### `GeoVectorTools.enrich_features`

Merge named enrichment CSVs into a base CSV.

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
The utility is independent of the caller and of the CSVs' subject matter.

**Functions:**

Name | Description
---- | -----------
[`add_cli_arguments`](#GeoVectorTools.enrich_features.add_cli_arguments) | Register operation-specific command-line arguments.
[`execute_cli`](#GeoVectorTools.enrich_features.execute_cli) | Execute the operation with parsed arguments and return its original status.
[`read_features_csv`](#GeoVectorTools.enrich_features.read_features_csv) | Read a joinable CSV, explaining empty files and missing ID headers.
[`read_merge_configuration`](#GeoVectorTools.enrich_features.read_merge_configuration) | Load a merge-only YAML; reject accidental extraction configurations.
[`resolve_enrichment_inputs`](#GeoVectorTools.enrich_features.resolve_enrichment_inputs) | Associate ``--enrichment NAME=FILE`` arguments with YAML rules by name.
[`write_csv_atomically`](#GeoVectorTools.enrich_features.write_csv_atomically) | Publish a complete CSV only after writing it successfully.

#### `GeoVectorTools.enrich_features.add_cli_arguments`

```python
add_cli_arguments(parser: argparse.ArgumentParser) -> None
```

Register operation-specific command-line arguments.

#### `GeoVectorTools.enrich_features.execute_cli`

```python
execute_cli(args: argparse.Namespace) -> int | None
```

Execute the operation with parsed arguments and return its original status.

#### `GeoVectorTools.enrich_features.read_features_csv`

```python
read_features_csv(path: Path, id_column: str, *, role: str) -> pd.DataFrame
```

Read a joinable CSV, explaining empty files and missing ID headers.

#### `GeoVectorTools.enrich_features.read_merge_configuration`

```python
read_merge_configuration(path: Path) -> dict[str, Any]
```

Load a merge-only YAML; reject accidental extraction configurations.

#### `GeoVectorTools.enrich_features.resolve_enrichment_inputs`

```python
resolve_enrichment_inputs(arguments: list[str], configuration: dict[str, Any]) -> list[dict[str, Any]]
```

Associate ``--enrichment NAME=FILE`` arguments with YAML rules by name.

The YAML ``enrichment`` mapping supplies merge columns and update modes;
paths come only from the CLI. Order and filename conventions have no meaning.
Each configured name requires one supplied input. Additional named inputs
are permitted but never opened or validated. Duplicate CLI names, missing
selected names, or invalid selected rules fail before output is written.

#### `GeoVectorTools.enrich_features.write_csv_atomically`

```python
write_csv_atomically(frame: pd.DataFrame, path: Path) -> None
```

Publish a complete CSV only after writing it successfully.

### `GeoVectorTools.enrichment_manager`

**Classes:**

Name | Description
---- | -----------
[`EnrichmentManager`](#GeoVectorTools.enrichment_manager.EnrichmentManager) | 

#### `GeoVectorTools.enrichment_manager.EnrichmentManager`

```python
EnrichmentManager(log_level: int)
```

**Functions:**

Name | Description
---- | -----------
[`read_file`](#GeoVectorTools.enrichment_manager.EnrichmentManager.read_file) | Read enrichment file and add enrichment data.

##### `GeoVectorTools.enrichment_manager.EnrichmentManager.read_file`

```python
read_file(enrichment_path: Path, enrich_cols: List[str])
```

Read enrichment file and add enrichment data.

### `GeoVectorTools.extract_features`

Export a geographically bounded PostGIS category population to CSV.

Run: python -m TileWorks.extract_features --config config/omt_peaks.yml      --bbox '-126,24.5,-102,50' --database 'host=localhost dbname=gis'      --output build/peaks_base_features.csv

Requires PyYAML and psycopg 3 (pip install 'psycopg[binary]' PyYAML).
View owns eligibility; profile owns exported columns; normalization is pure.

**Functions:**

Name | Description
---- | -----------
[`add_cli_arguments`](#GeoVectorTools.extract_features.add_cli_arguments) | Register operation-specific command-line arguments.
[`build_sql`](#GeoVectorTools.extract_features.build_sql) | Generate trusted identifier-quoted SQL; BBOX and tag keys are parameters.
[`execute_cli`](#GeoVectorTools.extract_features.execute_cli) | Execute the operation with parsed arguments and return its original status.
[`load_spec`](#GeoVectorTools.extract_features.load_spec) | Read a VectorLayers config; validate the extraction-specific contract.

#### `GeoVectorTools.extract_features.add_cli_arguments`

```python
add_cli_arguments(parser: argparse.ArgumentParser) -> None
```

Register operation-specific command-line arguments.

#### `GeoVectorTools.extract_features.build_sql`

```python
build_sql(relation, identity, columns, tags, include_tag_count = False)
```

Generate trusted identifier-quoted SQL; BBOX and tag keys are parameters.

#### `GeoVectorTools.extract_features.execute_cli`

```python
execute_cli(args: argparse.Namespace) -> int | None
```

Execute the operation with parsed arguments and return its original status.

#### `GeoVectorTools.extract_features.load_spec`

```python
load_spec(path, profile = 'base_features', layer_name = None, include_tag_count = False)
```

Read a VectorLayers config; validate the extraction-specific contract.

### `GeoVectorTools.extract_gpkg`

Extract GeoPackage layers to the extent and CRS of a reference raster.

**Functions:**

Name | Description
---- | -----------
[`add_cli_arguments`](#GeoVectorTools.extract_gpkg.add_cli_arguments) | Register operation-specific command-line arguments.
[`execute_cli`](#GeoVectorTools.extract_gpkg.execute_cli) | Execute the operation with parsed arguments and return its original status.

#### `GeoVectorTools.extract_gpkg.add_cli_arguments`

```python
add_cli_arguments(parser: argparse.ArgumentParser) -> None
```

Register operation-specific command-line arguments.

#### `GeoVectorTools.extract_gpkg.execute_cli`

```python
execute_cli(args: argparse.Namespace) -> int | None
```

Execute the operation with parsed arguments and return its original status.

### `GeoVectorTools.extract_osm`

Extracts configured features and tags from an OSM file to a CSV file.

**Classes:**

Name | Description
---- | -----------
[`ExtractOsm`](#GeoVectorTools.extract_osm.ExtractOsm) | Coordinates the extraction pipeline from raw OSM to a base CSV feature file.

#### `GeoVectorTools.extract_osm.ExtractOsm`

```python
ExtractOsm(file_paths: Dict[str, Path], configuration: dict) -> None
```

Coordinates the extraction pipeline from raw OSM to a base CSV feature file.

**Functions:**

Name | Description
---- | -----------
[`display_config`](#GeoVectorTools.extract_osm.ExtractOsm.display_config) | Displays the loaded configuration for keys and features.
[`extract_nodes`](#GeoVectorTools.extract_osm.ExtractOsm.extract_nodes) | Parses the OSM file and extracts node features.
[`output_nodes`](#GeoVectorTools.extract_osm.ExtractOsm.output_nodes) | Writes extracted feature data to the output CSV.
[`run`](#GeoVectorTools.extract_osm.ExtractOsm.run) | Executes the OSM to CSV extraction workflow.

##### `GeoVectorTools.extract_osm.ExtractOsm.display_config`

```python
display_config() -> None
```

Displays the loaded configuration for keys and features.

##### `GeoVectorTools.extract_osm.ExtractOsm.extract_nodes`

```python
extract_nodes() -> None
```

Parses the OSM file and extracts node features.

##### `GeoVectorTools.extract_osm.ExtractOsm.output_nodes`

```python
output_nodes() -> None
```

Writes extracted feature data to the output CSV.

##### `GeoVectorTools.extract_osm.ExtractOsm.run`

```python
run() -> None
```

Executes the OSM to CSV extraction workflow.

### `GeoVectorTools.feature_normalization`

Independent, pure normalization of approved source attributes.

Unknown keys are preserved as text. Missing and invalid numeric values become
None, never zero; the caller records conversion failures separately.

**Functions:**

Name | Description
---- | -----------
[`normalize_field`](#GeoVectorTools.feature_normalization.normalize_field) | Return (canonical value, invalid_conversion).

#### `GeoVectorTools.feature_normalization.normalize_field`

```python
normalize_field(name: str, value)
```

Return (canonical value, invalid_conversion).

### `GeoVectorTools.filter_osm`

filter_osm.py

create a filtered subset of an OSM file based
on a shared Classification configuration.

It acts as a wrapper around the `osmium tags-filter` CLI tool.

**Functions:**

Name | Description
---- | -----------
[`build_filter_expressions`](#GeoVectorTools.filter_osm.build_filter_expressions) | Translates the YAML configuration 'keys' section into Osmium filter expressions.
[`check_dependencies`](#GeoVectorTools.filter_osm.check_dependencies) | Ensures osmium-tool is installed and in the PATH.

#### `GeoVectorTools.filter_osm.build_filter_expressions`

```python
build_filter_expressions(config: Dict) -> List[str]
```

Translates the YAML configuration 'keys' section into Osmium filter expressions.

Format:
- Specific values: nwr/key=value1,value2
- Any value:       nwr/key

#### `GeoVectorTools.filter_osm.check_dependencies`

```python
check_dependencies()
```

Ensures osmium-tool is installed and in the PATH.

### `GeoVectorTools.filter_wikipedia_cache_tsv`

Create a TSV subset of Wikipedia cache records with wikipedia_length > 0.

Each matching record is preserved as a row, with summary text normalized by
clean_summary() so every TSV record remains on one physical line.

**Functions:**

Name | Description
---- | -----------
[`clean_summary`](#GeoVectorTools.filter_wikipedia_cache_tsv.clean_summary) | Normalize summary whitespace while preserving the text content.
[`filtered_records`](#GeoVectorTools.filter_wikipedia_cache_tsv.filtered_records) | Yield full records whose wikipedia_length is numeric and greater than zero.
[`get_wikipedia_records`](#GeoVectorTools.filter_wikipedia_cache_tsv.get_wikipedia_records) | Return the Wikipedia record mapping.
[`load_json`](#GeoVectorTools.filter_wikipedia_cache_tsv.load_json) | Load and validate a JSON object.
[`scalarize`](#GeoVectorTools.filter_wikipedia_cache_tsv.scalarize) | Convert nested values to compact JSON so all record fields fit in TSV cells.
[`write_tsv`](#GeoVectorTools.filter_wikipedia_cache_tsv.write_tsv) | Filter records, clean summaries, and write the result as TSV.

#### `GeoVectorTools.filter_wikipedia_cache_tsv.clean_summary`

```python
clean_summary(text: str) -> str
```

Normalize summary whitespace while preserving the text content.

#### `GeoVectorTools.filter_wikipedia_cache_tsv.filtered_records`

```python
filtered_records(records: dict[str, Any])
```

Yield full records whose wikipedia_length is numeric and greater than zero.

#### `GeoVectorTools.filter_wikipedia_cache_tsv.get_wikipedia_records`

```python
get_wikipedia_records(cache: dict[str, Any]) -> dict[str, Any]
```

Return the Wikipedia record mapping.

Schema-v2 shared caches store records under ``wikipedia``. A direct
Wikipedia record mapping is also accepted.

#### `GeoVectorTools.filter_wikipedia_cache_tsv.load_json`

```python
load_json(path: Path) -> dict[str, Any]
```

Load and validate a JSON object.

#### `GeoVectorTools.filter_wikipedia_cache_tsv.scalarize`

```python
scalarize(value: Any) -> str | int | float | bool | None
```

Convert nested values to compact JSON so all record fields fit in TSV cells.

#### `GeoVectorTools.filter_wikipedia_cache_tsv.write_tsv`

```python
write_tsv(records: dict[str, Any], output_path: Path) -> tuple[int, int]
```

Filter records, clean summaries, and write the result as TSV.

### `GeoVectorTools.generate_area_score`

Generates a category-aware 'area_score' from raw OSM feature area.

This script creates a feature that translates the raw area of a geographic
feature (e.g., a park or stadium) into a meaningful importance score. It is
designed to solve three common problems in geospatial feature engineering,
producing a final score that is comparable across different feature types.

The process is as follows:

1.  **Outlier Clipping (Optional):** To prevent extreme outliers (e.g., a state
    forest tagged as a 'park') from skewing the results, the script first
    applies a configurable clipping threshold to cap the maximum area for
    specified sub-categories.

2.  **Two-Track Scoring (Points vs. Polygons):** The script separates features
    based on their geometry type to handle inconsistent mapping in OSM:
    - **Points (area = 0):** Are assigned a fixed, constant low score. This
      acknowledges their presence without making inaccurate area imputations.
    - **Polygons (area > 0):** Are passed to a more sophisticated blended
      scoring algorithm.

3.  **Blended Score Calculation (for Polygons):** To create a score that reflects
    both a feature's rank and its absolute size, a weighted average of two
    metrics is calculated for each polygon, grouped by `sub_category`:
    - **Relative Score (Percentile Rank):** Measures how a feature's area
      ranks against its direct peers (e.g., this airport vs. all other
      airports).
    - **Absolute Score (Normalization by Effective Maximum):** Measures a
      feature's area as a percentage of a "realistic maximum" for its
      category, which is calculated as the mean area of the top percentile of
      features (e.g., the top 10%).

4.  **Final Per-Category Scaling:** The resulting 0-100 blended score is then
    scaled to a configurable maximum value for each `sub_category`. This step
    encodes the domain knowledge that area is a more significant indicator of
    importance for a 'stadium' (e.g., scaled to a max of 100) than it is for
    a 'restaurant' (e.g., scaled to a max of 15).

The final `area_score` is a consistent and comparable feature ready for use
in downstream machine learning models.

**Functions:**

Name | Description
---- | -----------
[`main`](#GeoVectorTools.generate_area_score.main) | Main script execution.

#### `GeoVectorTools.generate_area_score.main`

```python
main() -> None
```

Main script execution.

### `GeoVectorTools.geo_fuzzy_match`

A generic utility to link records between two geospatial datasets.

This script solves the common challenge of joining two geospatial datasets that
lack a shared, unique identifier. It identifies the best match for each record
in an "auxiliary" dataset by evaluating its spatial proximity and name similarity
against records in a "master" dataset.

The matching algorithm is a multi-stage process that combines spatial and
textual analysis to identify high-quality matches:

1.  **Spatial Index Construction:** The script builds an in-memory R-tree spatial
    index from the coordinates of all records in the master file. This data
    structure enables computationally efficient geographic queries.

2.  **Candidate Search (Spatial Filter):** For each auxiliary record, the script
    queries the spatial index to identify a small subset of candidate matches
    from the master file. This search is limited to records within a configured
    spatial radius (e.g., 150 meters), significantly reducing the number of
    name comparisons required.

3.  **Text Normalization:** To ensure accurate comparisons, all names from both
    datasets are processed through a normalization pipeline. This involves
    Unicode normalization (to resolve accents and special characters like ‘ vs. ’),
    removal of punctuation, and the stripping of configurable 'noise words.'

4.  **Configurable Text Scoring:** The script calculates a name similarity score
    using a configurable strategy. The recommended 'harmonic_partial' mode
    combines an overall similarity metric (`token_sort_ratio`) with a core
    substring match metric (`partial_ratio`) to produce a score that is robust
    to both minor typos and variations in naming specificity.

5.  **Piecewise Quality Scoring:** The script translates both the raw name score
    and the raw distance (in meters) into normalized quality scores (0-100) using
    configurable, piecewise linear functions. This allows for the modeling of
    non-linear relationships, such as creating a "dead zone" where very close
    points receive a maximum score or a steep "falloff" for poor name matches.

6.  **Final Combined Score & Match Decision:** A final, holistic match score is
    calculated by combining the name and distance quality scores using a
    harmonic mean. This method strongly penalizes imbalance, ensuring a
    candidate must score highly on BOTH proximity and name similarity to qualify.
    A candidate is considered a definitive match only if this final combined
    score is above a configured threshold.

<details class="usage" open markdown="1">
<summary>Usage</summary>

This utility is designed to be run as a command-line tool which can be integrated
into a data pipeline. It consumes two CSV files and a YAML configuration file,
and produces an enrichment CSV containing the matched data.

</details>

<details class="input-file-requirements" open markdown="1">
<summary>Input File Requirements</summary>

- --master: A CSV file for the master dataset. Must contain at least the
  following columns as defined in the config: a unique ID,
  a name, 'lon', and 'lat'.
- --auxiliary: A CSV file for the auxiliary dataset. Must contain at least
  a name, 'lon', and 'lat', as well as any data columns to be merged.

</details>

<details class="example-usage" open markdown="1">
<summary>Example Usage</summary>

python geo_fuzzy.py \
    --master /path/to/restaurants.csv \
    --auxiliary /path/to/health_ratings.csv \
    --config /path/to/match_config.yml \
    --output /path/to/matched_scores.csv

</details>

**Functions:**

Name | Description
---- | -----------
[`add_cli_arguments`](#GeoVectorTools.geo_fuzzy_match.add_cli_arguments) | Register operation-specific command-line arguments.
[`execute_cli`](#GeoVectorTools.geo_fuzzy_match.execute_cli) | Execute the operation with parsed arguments and return its original status.
[`load_and_prepare_gdf`](#GeoVectorTools.geo_fuzzy_match.load_and_prepare_gdf) | Loads a CSV, validates columns, cleans coordinates, and creates a GeoDataFrame.
[`match_and_format_results`](#GeoVectorTools.geo_fuzzy_match.match_and_format_results) | Iterates through auxiliary records, finds matches, and formats results.

#### `GeoVectorTools.geo_fuzzy_match.add_cli_arguments`

```python
add_cli_arguments(parser: argparse.ArgumentParser) -> None
```

Register operation-specific command-line arguments.

#### `GeoVectorTools.geo_fuzzy_match.execute_cli`

```python
execute_cli(args: argparse.Namespace) -> int | None
```

Execute the operation with parsed arguments and return its original status.

#### `GeoVectorTools.geo_fuzzy_match.load_and_prepare_gdf`

```python
load_and_prepare_gdf(file_path: Path, required_columns: List[str], id_col: str = None) -> gpd.GeoDataFrame
```

Loads a CSV, validates columns, cleans coordinates, and creates a GeoDataFrame.

#### `GeoVectorTools.geo_fuzzy_match.match_and_format_results`

```python
match_and_format_results(args: argparse.Namespace, aux_gdf: gpd.GeoDataFrame, spatial_index: SpatialIndex, config: dict, name_curve: List[Dict], distance_curve: List[Dict]) -> (List[Dict], List[Dict])
```

Iterates through auxiliary records, finds matches, and formats results.

### `GeoVectorTools.gpkg_calc`

Calculate a named derived column in a GeoPackage layer.

<details class="example" open markdown="1">
<summary>Example</summary>

gpkg-calc input.gpkg output.gpkg         --layer rivers         --column weight         --calc catchment_strahler

</details>

The input GeoPackage is copied to the output first, then only the requested
layer is modified. Other layers, indexes, metadata, and attributes are preserved.

GeoPackage writes are performed through GDAL/OGR rather than Python's raw
``sqlite3`` connection. A spatially indexed GeoPackage may contain triggers
that call GeoPackage spatial functions such as ``ST_IsEmpty``; those functions
are registered by the GDAL GeoPackage driver but are not available in a plain
Python SQLite connection.

Calculators:
- catchment_strahler - Cartographic river weight from catchment area and Strahler order

**Classes:**

Name | Description
---- | -----------
[`Calculator`](#GeoVectorTools.gpkg_calc.Calculator) | Definition of one named calculated-column operation.

**Functions:**

Name | Description
---- | -----------
[`add_cli_arguments`](#GeoVectorTools.gpkg_calc.add_cli_arguments) | Register operation-specific command-line arguments.
[`calculate_column`](#GeoVectorTools.gpkg_calc.calculate_column) | Create or replace one calculated column through GDAL/OGR.
[`column_info`](#GeoVectorTools.gpkg_calc.column_info) | Return column-name to declared-type mapping for a table.
[`execute_cli`](#GeoVectorTools.gpkg_calc.execute_cli) | Execute the operation with parsed arguments and return its original status.
[`inspect_layer`](#GeoVectorTools.gpkg_calc.inspect_layer) | Validate the target layer and return its column definitions.
[`quote_identifier`](#GeoVectorTools.gpkg_calc.quote_identifier) | Quote one SQLite identifier safely.
[`require_program`](#GeoVectorTools.gpkg_calc.require_program) | Return an executable path or fail with a clear message.
[`run_gdal_sql`](#GeoVectorTools.gpkg_calc.run_gdal_sql) | Execute one modifying SQLite statement through the GDAL GeoPackage driver.
[`table_exists`](#GeoVectorTools.gpkg_calc.table_exists) | Return whether an ordinary SQLite table exists.
[`validate_paths`](#GeoVectorTools.gpkg_calc.validate_paths) | Validate source and destination paths.

#### `GeoVectorTools.gpkg_calc.Calculator`

```python
Calculator(name: str, required_columns: tuple[str, ...], output_sql_type: str, description: str, sql_expression: str) -> None
```

Definition of one named calculated-column operation.

#### `GeoVectorTools.gpkg_calc.add_cli_arguments`

```python
add_cli_arguments(parser: argparse.ArgumentParser) -> None
```

Register operation-specific command-line arguments.

#### `GeoVectorTools.gpkg_calc.calculate_column`

```python
calculate_column(ogrinfo: str, output_gpkg: Path, *, layer: str, column: str, calculator: Calculator) -> None
```

Create or replace one calculated column through GDAL/OGR.

#### `GeoVectorTools.gpkg_calc.column_info`

```python
column_info(connection: sqlite3.Connection, table: str) -> dict[str, str]
```

Return column-name to declared-type mapping for a table.

#### `GeoVectorTools.gpkg_calc.execute_cli`

```python
execute_cli(args: argparse.Namespace) -> int | None
```

Execute the operation with parsed arguments and return its original status.

#### `GeoVectorTools.gpkg_calc.inspect_layer`

```python
inspect_layer(gpkg: Path, *, layer: str, calculator: Calculator, destination_column: str) -> dict[str, str]
```

Validate the target layer and return its column definitions.

Plain sqlite3 is intentionally used only for read-only schema inspection.
All GeoPackage writes are delegated to GDAL/OGR.

#### `GeoVectorTools.gpkg_calc.quote_identifier`

```python
quote_identifier(name: str) -> str
```

Quote one SQLite identifier safely.

#### `GeoVectorTools.gpkg_calc.require_program`

```python
require_program(name: str) -> str
```

Return an executable path or fail with a clear message.

#### `GeoVectorTools.gpkg_calc.run_gdal_sql`

```python
run_gdal_sql(ogrinfo: str, gpkg: Path, sql: str) -> None
```

Execute one modifying SQLite statement through the GDAL GeoPackage driver.

#### `GeoVectorTools.gpkg_calc.table_exists`

```python
table_exists(connection: sqlite3.Connection, table: str) -> bool
```

Return whether an ordinary SQLite table exists.

#### `GeoVectorTools.gpkg_calc.validate_paths`

```python
validate_paths(input_gpkg: Path, output_gpkg: Path) -> None
```

Validate source and destination paths.

### `GeoVectorTools.import_wikipedia_cache`

One-time, offline migration of the schema-v2 Wikipedia JSON cache to SQLite.

The JSON source is never modified. The requested destination must not exist.
The database is published only after exhaustive round-trip and index verification.
This is a migration tool, NOT a JSON compatibility layer for runtime consumers.

**Functions:**

Name | Description
---- | -----------
[`add_cli_arguments`](#GeoVectorTools.import_wikipedia_cache.add_cli_arguments) | Register operation-specific command-line arguments.
[`execute_cli`](#GeoVectorTools.import_wikipedia_cache.execute_cli) | Execute the operation with parsed arguments and return its original status.

#### `GeoVectorTools.import_wikipedia_cache.add_cli_arguments`

```python
add_cli_arguments(parser: argparse.ArgumentParser) -> None
```

Register operation-specific command-line arguments.

#### `GeoVectorTools.import_wikipedia_cache.execute_cli`

```python
execute_cli(args: argparse.Namespace) -> int | None
```

Execute the operation with parsed arguments and return its original status.

### `GeoVectorTools.lake_synthetic_depth`

Generate illustrative lake and river depths from mapped water polygons.

Create a synthetic bathymetry raster when measured depth data is unavailable.
Lake depths increase smoothly away from shore, with lake size and estimated
shoreline slope influencing the deepest water. Choose a curved basin or a
broad, flat-bottomed basin to control the resulting underwater shape.

The output is suitable for shaded or colorized cartographic water rendering,
not navigation, hydrologic modeling, or measured bathymetry. Rivers receive
a constant synthetic depth.

<details class="technical" open markdown="1">
<summary>Technical</summary>

Lake basins use a normalized Poisson solution on each entire source
polygon before clipping to the output DEM extent. A cap limits estimated
maximum depth. Output is a DEM-aligned float32 GeoTIFF with NoData on land.
Requires NumPy, SciPy, Rasterio, Fiona, Shapely, and PyProj.

</details>

**Functions:**

Name | Description
---- | -----------
[`add_cli_arguments`](#GeoVectorTools.lake_synthetic_depth.add_cli_arguments) | Register operation-specific command-line arguments.
[`basin_depth`](#GeoVectorTools.lake_synthetic_depth.basin_depth) | Calculate one lake's complete synthetic depth basin.
[`execute_cli`](#GeoVectorTools.lake_synthetic_depth.execute_cli) | Execute the operation with parsed arguments and return its original status.
[`lake_max_depth`](#GeoVectorTools.lake_synthetic_depth.lake_max_depth) | Estimate a lake's maximum synthetic depth from its size and shoreline slope.
[`lake_synthetic_depth`](#GeoVectorTools.lake_synthetic_depth.lake_synthetic_depth) | Generate a synthetic depth raster for lakes and rivers.
[`load_slopes`](#GeoVectorTools.lake_synthetic_depth.load_slopes) | Load shoreline-slope measurements for water features.
[`physical_scale`](#GeoVectorTools.lake_synthetic_depth.physical_scale) | Estimate ground meters per coordinate unit near a location.
[`poisson_basin`](#GeoVectorTools.lake_synthetic_depth.poisson_basin) | Calculate a smoothly varying interior basin field from a water mask.
[`rounded_basin_field_plateau`](#GeoVectorTools.lake_synthetic_depth.rounded_basin_field_plateau) | Shape a lake basin with a flat deep floor.
[`rounded_basin_field_roundness`](#GeoVectorTools.lake_synthetic_depth.rounded_basin_field_roundness) | Shape a lake basin with continuously curved depth transitions.
[`select_slope`](#GeoVectorTools.lake_synthetic_depth.select_slope) | Select a trustworthy shoreline slope or its configured fallback.

#### `GeoVectorTools.lake_synthetic_depth.add_cli_arguments`

```python
add_cli_arguments(p: argparse.ArgumentParser) -> None
```

Register operation-specific command-line arguments.

#### `GeoVectorTools.lake_synthetic_depth.basin_depth`

```python
basin_depth(geom, slope, ref, *, grid_m, max_cells, depth_cap, depth_scale = 0.3, basin_profile = 'plateau', basin_roundness = 2.0, plateau_ratio = 0.55)
```

Calculate one lake's complete synthetic depth basin.

Produces a depth field that increases from shoreline to an estimated
maximum, with the selected rounded or plateau-shaped interior.

<details class="technical" open markdown="1">
<summary>Technical</summary>

Solves on the entire lake polygon, optionally increasing solver cell
size to honor ``max_cells``, then returns depth and spatial transform.

</details>

#### `GeoVectorTools.lake_synthetic_depth.execute_cli`

```python
execute_cli(args: argparse.Namespace) -> int | None
```

Execute the operation with parsed arguments and return its original status.

#### `GeoVectorTools.lake_synthetic_depth.lake_max_depth`

```python
lake_max_depth(geom, slope, ground_per_map, *, depth_cap, depth_scale)
```

Estimate a lake's maximum synthetic depth from its size and shoreline slope.

The depth cap limits the result; it does not assign measured bathymetry.

<details class="technical" open markdown="1">
<summary>Technical</summary>

Uses the characteristic radius ``sqrt(area / pi)`` converted to ground
meters, multiplied by slope and ``depth_scale``.

</details>

#### `GeoVectorTools.lake_synthetic_depth.lake_synthetic_depth`

```python
lake_synthetic_depth(gpkg, slope_csv, reference_dem, output_tif, *, layer = 'water', grid_m = 8.0, max_cells = 250000, depth_cap = 35.0, river_depth = 5.0, depth_scale = 0.3, basin_profile = 'plateau', basin_roundness = 2.0, plateau_ratio = 0.55, min_samples = 16, default_slope = DEFAULT_SLOPE, overwrite = False, skip_rivers = False, verbose = False, progress = True, overlap_policy = 'max-depth')
```

Generate a synthetic depth raster for lakes and rivers.

Use this step to give mapped water bodies a plausible underwater shape without
bathymetric surveys. Lakes deepen from their shorelines toward their centers;
large lakes and steeper shoreline slopes can produce greater depths, up to the
configured cap. The ``plateau`` profile creates a flatter deep basin, while
``roundness`` keeps the basin continuously curved. Rivers use one constant
depth. The resulting raster can be styled in the Hydro-RenderDepth step.

This is an illustrative cartographic model, not a measurement of lake depth.
The model cannot represent actual underwater channels or bathymetric features.

<details class="configuration" open markdown="1">
<summary>Configuration</summary>

grid-m:
    Target basin-solver cell size in ground meters (default 8). Smaller
    cells retain finer shoreline detail but take longer to process. Large
    lakes may use coarser cells to stay within the solver cell limit.
depth-cap:
    Upper limit on estimated lake depth, in meters (default 35).
    Lower values keep deep water shallower; this does not force every
    lake to reach the cap.
basin-profile:
    Basin shape: ``plateau`` makes a flat deep floor; ``roundness``
    produces a continuously curved basin. Default: ``plateau``.
basin-roundness:
    Curvature control for ``roundness`` profiles (default 2). Higher
    values deepen the interior more rapidly away from the shore.
    Ignored when ``basin-profile`` is ``plateau``.
plateau-ratio:
    Fraction of the normalized basin potential at which the flat floor
    begins (default 0.55). Lower values produce a broader flat floor;
    higher values leave more sloping basin sides. Range: 0–1, exclusive of 0.
river-depth:
    Constant synthetic depth of river polygons, in meters (default 5).
    Does not affect lake depths. Match this value in the downstream
    renderer when using river-specific styling.
depth-scale:
    Scales the estimated maximum depth from shoreline slope and lake size
    before the cap is applied (default 0.3). Higher values deepen lakes.
max-cells:
    Approximate upper limit on cells used to solve each lake basin
    (default 250000). Large lakes may use a coarser grid to stay within it.
min-samples:
    Minimum shoreline-slope samples needed to trust a measured slope
    (default 16). Otherwise the fallback slope is used.
default-slope:
    Fallback shoreline slope when measurements are unavailable or
    unreliable (default 0.02). Influences estimated maximum lake depth.
skip-rivers:
    Exclude river polygons from the output. Use when rivers are provided
    by another layer. Default: false.
overlap-policy:
    ``max-depth`` keeps the deeper value where water polygons overlap;
    ``error`` stops processing on overlaps. Default: ``max-depth``.

</details>

<details class="technical" open markdown="1">
<summary>Technical</summary>

Rasterizes each complete lake polygon and solves a Poisson field to
derive a normalized depth shape. Depth is capped after an area- and
slope-based estimate. The resulting basin is resampled to the reference
DEM grid. Very small lakes can use constant-depth fallback values.
Missing or untrusted slope records use ``default_slope``. Rivers are
distinguished using the slope CSV status ``EXCLUDED_RIVER``.

The selected solver grid is a lower bound on cell size, not a guaranteed
output resolution. The raster output follows the reference DEM grid.

</details>

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`gpkg` |  | Source GeoPackage containing water polygons. | *required*
`slope_csv` |  | Shoreline-slope records keyed by polygon feature ID. | *required*
`reference_dem` |  | Raster defining the output extent, grid, and CRS. | *required*
`output_tif` |  | Destination synthetic-depth GeoTIFF. | *required*
`layer` |  | GeoPackage layer containing water polygons. | <code>'water'</code>
`grid_m` |  | Target basin computation cell size in ground meters. | <code>8.0</code>
`max_cells` |  | Approximate maximum basin-solver cells per lake. | <code>250000</code>
`depth_cap` |  | Maximum synthetic lake depth in meters. | <code>35.0</code>
`river_depth` |  | Constant river depth in meters. | <code>5.0</code>
`depth_scale` |  | Multiplier for estimated maximum lake depth. | <code>0.3</code>
`basin_profile` |  | Basin shape, either ``plateau`` or ``roundness``. | <code>'plateau'</code>
`basin_roundness` |  | Power-curve shaping parameter for ``roundness``. | <code>2.0</code>
`plateau_ratio` |  | Normalized threshold for the ``plateau`` floor. | <code>0.55</code>
`min_samples` |  | Required slope observations for a measured estimate. | <code>16</code>
`default_slope` |  | Fallback shoreline slope. | <code>[DEFAULT_SLOPE](#GeoVectorTools.lake_synthetic_depth.DEFAULT_SLOPE)</code>
`overwrite` |  | Whether to replace an existing output file. | <code>False</code>
`skip_rivers` |  | Whether to omit river polygons. | <code>False</code>
`verbose` |  | Whether to log per-feature diagnostics. | <code>False</code>
`progress` |  | Whether to display a progress indicator. | <code>True</code>
`overlap_policy` |  | Policy for overlapping polygons. | <code>'max-depth'</code>

**Returns:**

Name | Type | Description
---- | ---- | -----------
`list` |  | Per-feature processing results and diagnostic status.

**Raises:**

Type | Description
---- | -----------
<code>[ValueError](#ValueError)</code> | If inputs or configuration are invalid.
<code>[RuntimeError](#RuntimeError)</code> | If the Poisson basin solver fails to converge.
<code>[OSError](#OSError)</code> | If inputs or output cannot be accessed.

#### `GeoVectorTools.lake_synthetic_depth.load_slopes`

```python
load_slopes(csv_path)
```

Load shoreline-slope measurements for water features.

<details class="technical" open markdown="1">
<summary>Technical</summary>

Reads a CSV keyed by polygon feature ID and rejects missing required
columns or duplicate IDs.

</details>

#### `GeoVectorTools.lake_synthetic_depth.physical_scale`

```python
physical_scale(ref, x, y)
```

Estimate ground meters per coordinate unit near a location.

<details class="technical" open markdown="1">
<summary>Technical</summary>

Converts two local 100-unit offsets through geographic coordinates
and computes geodesic distances on WGS84.

</details>

#### `GeoVectorTools.lake_synthetic_depth.poisson_basin`

```python
poisson_basin(mask: np.ndarray, cell_m: float) -> np.ndarray
```

Calculate a smoothly varying interior basin field from a water mask.

<details class="technical" open markdown="1">
<summary>Technical</summary>

Solves ``-Laplace(u) = 1`` with zero potential at the shoreline using
a sparse conjugate-gradient operator.

</details>

#### `GeoVectorTools.lake_synthetic_depth.rounded_basin_field_plateau`

```python
rounded_basin_field_plateau(potential, wet, *, plateau_ratio = 0.55)
```

Shape a lake basin with a flat deep floor.

The floor begins once the normalized potential reaches ``plateau_ratio``;
shallower regions transition smoothly from the shoreline.

<details class="technical" open markdown="1">
<summary>Technical</summary>

Uses a quadratic ease-out ``2*s - s*s`` after scaling potential by
``plateau_ratio``; values beyond the threshold are one.

</details>

#### `GeoVectorTools.lake_synthetic_depth.rounded_basin_field_roundness`

```python
rounded_basin_field_roundness(potential, wet, *, roundness = 2.0)
```

Shape a lake basin with continuously curved depth transitions.

The shoreline stays at zero depth while the interior deepens smoothly.

<details class="technical" open markdown="1">
<summary>Technical</summary>

Uses the power curve ``1 - (1 - u) ** roundness`` on normalized
Poisson potential; the curve preserves the endpoints.

</details>

#### `GeoVectorTools.lake_synthetic_depth.select_slope`

```python
select_slope(row, min_samples, default_slope)
```

Select a trustworthy shoreline slope or its configured fallback.

<details class="technical" open markdown="1">
<summary>Technical</summary>

Returns both the slope and a provenance string. Missing, malformed,
or insufficiently sampled records use ``default_slope``.

</details>

### `GeoVectorTools.lakeshore_slope`

Estimate shoreline slope for each lake polygon in a GeoPackage and output in a CSV.

Read water polygons from a GeoPackage and sample a DEM-aligned slope raster
whose cell values are **degrees**. Sample points are taken
outside each polygon, approximately normal to its exterior shoreline.

Write a CSV keyed by each GeoPackage feature ID (``fid``).
An empty input layer produces a header-only CSV. Existing CLI flags and CSV
columns are retained, including legacy fields that no longer describe rings.
Potential cleanup:

Item    Cleanup
ring_pixel_count        Rename to sample_positions_in_raster
--outer-m       Remove
--debug-gpkg    Remove
--inner-m       Keep; it controls the landward offset

**Functions:**

Name | Description
---- | -----------
[`add_cli_arguments`](#GeoVectorTools.lakeshore_slope.add_cli_arguments) | Register operation-specific command-line arguments.
[`classify_water_feature`](#GeoVectorTools.lakeshore_slope.classify_water_feature) | Classify an OSM polygon for shoreline-slope sampling.
[`describe_feature_geometry`](#GeoVectorTools.lakeshore_slope.describe_feature_geometry) | Build an actionable feature identifier for geometry validation errors.
[`estimate_shoreline_slopes`](#GeoVectorTools.lakeshore_slope.estimate_shoreline_slopes) | Estimate per-feature shoreline slopes and atomically write a CSV.
[`execute_cli`](#GeoVectorTools.lakeshore_slope.execute_cli) | Execute the operation with parsed arguments and return its original status.
[`exterior_shorelines`](#GeoVectorTools.lakeshore_slope.exterior_shorelines) | Return the exterior boundary of each polygon component.
[`ground_pixel_dimensions_m`](#GeoVectorTools.lakeshore_slope.ground_pixel_dimensions_m) | Measure raster pixel dimensions in ground meters near a location.
[`sample_landward_shoreline_positions`](#GeoVectorTools.lakeshore_slope.sample_landward_shoreline_positions) | Choose shoreline positions and offset them outward from a lake.

#### `GeoVectorTools.lakeshore_slope.add_cli_arguments`

```python
add_cli_arguments(parser: argparse.ArgumentParser) -> None
```

Register operation-specific command-line arguments.

#### `GeoVectorTools.lakeshore_slope.classify_water_feature`

```python
classify_water_feature(properties: dict) -> tuple[str, str]
```

Classify an OSM polygon for shoreline-slope sampling.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`properties` | <code>[dict](#dict)</code> | OSM attributes from the GeoPackage, including any unexpanded ``other_tags`` values. | *required*

**Returns:**

Type | Description
---- | -----------
<code>[str](#str)</code> | tuple[str, str]: The water subtype and a status indicating whether the
<code>[str](#str)</code> | feature is eligible, excluded, or has an unspecified water subtype.

#### `GeoVectorTools.lakeshore_slope.describe_feature_geometry`

```python
describe_feature_geometry(feature, geometry) -> str
```

Build an actionable feature identifier for geometry validation errors.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`feature` |  | Fiona feature containing a local ID and OSM properties. | *required*
`geometry` |  | Shapely geometry, or ``None`` if the geometry is missing. | *required*

**Returns:**

Name | Type | Description
---- | ---- | -----------
`str` | <code>[str](#str)</code> | Feature identifiers and geometry validity details.

#### `GeoVectorTools.lakeshore_slope.estimate_shoreline_slopes`

```python
estimate_shoreline_slopes(gpkg: Path, slope_raster: Path, output: Path, *, layer = 'water', samples = 48, inner_m = None, outer_m = None, min_valid_fraction = 0.25, min_samples = 8, debug_gpkg = None, progress = True) -> list[dict]
```

Estimate per-feature shoreline slopes and atomically write a CSV.

For each eligible water polygon, sample slope-raster values at sparse points
immediately outside its exterior shoreline. Convert sampled slope angles
to grade for the synthetic-depth model. Invalid or insufficient samples
produce a status row rather than silently removing the feature.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`gpkg` | <code>[Path](#pathlib.Path)</code> | Input GeoPackage containing water polygons and stable local FIDs. | *required*
`slope_raster` | <code>[Path](#pathlib.Path)</code> | DEM-aligned, single-band slope raster in degrees. | *required*
`output` | <code>[Path](#pathlib.Path)</code> | Output CSV path; existing output is atomically replaced. | *required*
`layer` |  | GeoPackage layer name, default ``water``. | <code>'water'</code>
`samples` |  | Maximum candidate shoreline positions per polygon. | <code>48</code>
`inner_m` |  | Landward sample offset in ground meters. By default, twice the larger ground pixel dimension at the feature location. | <code>None</code>
`outer_m` |  | Legacy CLI constraint; must exceed the effective landward offset if supplied. No ring is created. | <code>None</code>
`min_valid_fraction` |  | Minimum fraction of in-bounds samples usable as slope measurements. | <code>0.25</code>
`min_samples` |  | Minimum number of valid samples for reported statistics. | <code>8</code>
`debug_gpkg` |  | Unsupported legacy option; providing it raises an error. | <code>None</code>
`progress` |  | Whether to show a progress bar. | <code>True</code>

**Returns:**

Type | Description
---- | -----------
<code>[list](#list)[[dict](#dict)]</code> | list[dict]: CSV records, one per input polygon, retaining stable FIDs.

**Raises:**

Type | Description
---- | -----------
<code>[ValueError](#ValueError)</code> | If arguments or input geometry/raster contracts are invalid.
<code>[OSError](#OSError)</code> | If source or output files cannot be accessed.

#### `GeoVectorTools.lakeshore_slope.execute_cli`

```python
execute_cli(args: argparse.Namespace) -> int | None
```

Execute the operation with parsed arguments and return its original status.

#### `GeoVectorTools.lakeshore_slope.exterior_shorelines`

```python
exterior_shorelines(geometry)
```

Return the exterior boundary of each polygon component.

Interior rings represent islands and are excluded from slope estimation.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`geometry` |  | Polygon or MultiPolygon water geometry. | *required*

**Returns:**

Name | Type | Description
---- | ---- | -----------
`list` |  | Nonempty exterior Shapely line rings.

#### `GeoVectorTools.lakeshore_slope.ground_pixel_dimensions_m`

```python
ground_pixel_dimensions_m(slope_dataset, x: float, y: float, to_geographic, geodesic) -> tuple[float, float]
```

Measure raster pixel dimensions in ground meters near a location.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`slope_dataset` |  | Open Rasterio slope dataset with a projected CRS. | *required*
`x` | <code>[float](#float)</code> | Sample location x-coordinate in raster CRS units. | *required*
`y` | <code>[float](#float)</code> | Sample location y-coordinate in raster CRS units. | *required*
`to_geographic` |  | Transformer from raster CRS to geographic coordinates. | *required*
`geodesic` |  | Geodesic calculator for ground distances. | *required*

**Returns:**

Type | Description
---- | -----------
<code>[tuple](#tuple)[[float](#float), [float](#float)]</code> | tuple[float, float]: Horizontal and vertical pixel lengths in meters.

**Raises:**

Type | Description
---- | -----------
<code>[ValueError](#ValueError)</code> | If either ground distance is nonfinite or nonpositive.

#### `GeoVectorTools.lakeshore_slope.sample_landward_shoreline_positions`

```python
sample_landward_shoreline_positions(geometry, sample_count: int, offset_crs_units: float) -> list[tuple[float, float]]
```

Choose shoreline positions and offset them outward from a lake.

Candidate positions are distributed by exterior shoreline length. The local
shoreline tangent determines two candidate normals; the first point not
covered by the lake is retained. Nearby *other* lakes are not excluded:
this is a visual terrain signal rather than a hydrological survey.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`geometry` |  | Water Polygon or MultiPolygon in the slope raster CRS. | *required*
`sample_count` | <code>[int](#int)</code> | Maximum positions to sample around all exterior rings. | *required*
`offset_crs_units` | <code>[float](#float)</code> | Outward offset expressed in the raster CRS units. | *required*

**Returns:**

Type | Description
---- | -----------
<code>[list](#list)[[tuple](#tuple)[[float](#float), [float](#float)]]</code> | list[tuple[float, float]]: Sample coordinates outside the polygon.

### `GeoVectorTools.logger_formatter`

Consistent severity logging and transient CLI progress output.

Permanent messages use newline-terminated logging. Transient progress is padded
and terminated with a carriage return, so it works in terminals and GeoFramework
without ANSI terminal control sequences.

**Classes:**

Name | Description
---- | -----------
[`ProgressWriter`](#GeoVectorTools.logger_formatter.ProgressWriter) | Write padded carriage-return progress through the configured log stream.
[`SeverityFormatter`](#GeoVectorTools.logger_formatter.SeverityFormatter) | Format each nonempty line with a consistent severity prefix.

**Functions:**

Name | Description
---- | -----------
[`configure_logging`](#GeoVectorTools.logger_formatter.configure_logging) | Configure root severity logging and progress to share one output stream.

#### `GeoVectorTools.logger_formatter.ProgressWriter`

```python
ProgressWriter(handler: _ProgressStreamHandler | None = None)
```

Write padded carriage-return progress through the configured log stream.

Create an instance after calling :func:`configure_logging`. The writer uses
the same stream and lock as permanent logs, preventing interleaved writes
from background monitoring threads.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`handler` | <code>[_ProgressStreamHandler](#GeoVectorTools.logger_formatter._ProgressStreamHandler) \| None</code> | Optional progress-aware handler, primarily for testing. | <code>None</code>

**Raises:**

Type | Description
---- | -----------
<code>[RuntimeError](#RuntimeError)</code> | If logging has not been configured with this module.

**Functions:**

Name | Description
---- | -----------
[`finish`](#GeoVectorTools.logger_formatter.ProgressWriter.finish) | Clear any remaining transient text before subsequent output.
[`write`](#GeoVectorTools.logger_formatter.ProgressWriter.write) | Replace the transient line, padding to erase previous characters.

##### `GeoVectorTools.logger_formatter.ProgressWriter.finish`

```python
finish() -> None
```

Clear any remaining transient text before subsequent output.

##### `GeoVectorTools.logger_formatter.ProgressWriter.write`

```python
write(message: str) -> None
```

Replace the transient line, padding to erase previous characters.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`message` | <code>[str](#str)</code> | Single-line, human-readable progress text. | *required*

**Raises:**

Type | Description
---- | -----------
<code>[ValueError](#ValueError)</code> | If the message contains a line terminator.

#### `GeoVectorTools.logger_formatter.SeverityFormatter`

Bases: <code>[Formatter](#logging.Formatter)</code>

Format each nonempty line with a consistent severity prefix.

#### `GeoVectorTools.logger_formatter.configure_logging`

```python
configure_logging(*, verbose: bool = False, stream: TextIO | None = None) -> None
```

Configure root severity logging and progress to share one output stream.

Replaces existing root handlers so repeated configuration does not
duplicate output. Call once from the CLI entry point, not library code.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`verbose` | <code>[bool](#bool)</code> | Enable DEBUG logging when true; otherwise INFO and above. | <code>False</code>
`stream` | <code>[TextIO](#typing.TextIO) \| None</code> | Optional output stream; defaults to standard error. | <code>None</code>

### `GeoVectorTools.match_wikipedia`

Validate cached Wikipedia/Wikidata lookups and build trusted output.

This utility performs no HTTP requests and never modifies either cache.

<details class="inputs" open markdown="1">
<summary>Inputs</summary>

- Feature CSV.
- Wikipedia/Wikidata metadata cache.
- wiki_categories.json containing P31 labels and recursive P279 parents.
- Category-specific validation YAML.

</details>

<details class="outputs" open markdown="1">
<summary>Outputs</summary>

- *_wikipedia_enrich.csv: ACCEPT rows only; safe for unconditional
  downstream use.
- *_wikipedia_diagnostics.csv: Every attempted row with full
  validation context.
- *_wikipedia_validated.tsv: ACCEPT rows with the full resolved
  Wikipedia record plus OSM/validation provenance; includes
  normalized summary plus summary_descriptive with item-name
  and common placename boilerplate removed for text analysis.

</details>

**Functions:**

Name | Description
---- | -----------
[`add_cli_arguments`](#GeoVectorTools.match_wikipedia.add_cli_arguments) | Register operation-specific command-line arguments.
[`clean_summary`](#GeoVectorTools.match_wikipedia.clean_summary) | Normalize summary whitespace while preserving the original text content.
[`evaluate_job_sanity`](#GeoVectorTools.match_wikipedia.evaluate_job_sanity) | Return (warnings, failures) for aggregate validation results.
[`execute_cli`](#GeoVectorTools.match_wikipedia.execute_cli) | Execute the operation with parsed arguments and return its original status.
[`expand_category_graph`](#GeoVectorTools.match_wikipedia.expand_category_graph) | Return (all reachable QIDs, ancestors-only QIDs) through recursive P279.
[`load_validation_config`](#GeoVectorTools.match_wikipedia.load_validation_config) | Load defaults plus the selected map category's validation policy.
[`log_reason_breakdown`](#GeoVectorTools.match_wikipedia.log_reason_breakdown) | Log validation-reason counts for one aggregate validation state.
[`log_validation_policy`](#GeoVectorTools.match_wikipedia.log_validation_policy) | Log the effective validation policy for the selected map category.
[`save_unmatched_category_breakdown`](#GeoVectorTools.match_wikipedia.save_unmatched_category_breakdown) | Save direct Wikidata P31 categories not covered by validation rules.
[`strip_summary_boilerplate`](#GeoVectorTools.match_wikipedia.strip_summary_boilerplate) | Build descriptive text for downstream lexical models.
[`validate_category`](#GeoVectorTools.match_wikipedia.validate_category) | Validate direct P31 values plus their recursive P279 ancestors.
[`validate_collected_data`](#GeoVectorTools.match_wikipedia.validate_collected_data) | Check raw cache completeness required for trusted enrichment.

#### `GeoVectorTools.match_wikipedia.add_cli_arguments`

```python
add_cli_arguments(parser: argparse.ArgumentParser) -> None
```

Register operation-specific command-line arguments.

#### `GeoVectorTools.match_wikipedia.clean_summary`

```python
clean_summary(value: object) -> str
```

Normalize summary whitespace while preserving the original text content.

#### `GeoVectorTools.match_wikipedia.evaluate_job_sanity`

```python
evaluate_job_sanity(counts: dict[str, int], sanity: dict[str, object]) -> tuple[list[str], list[str]]
```

Return (warnings, failures) for aggregate validation results.

Per-row REJECT/UNCERTAIN states are normal validation outcomes. These checks
look only for aggregate distributions that strongly suggest broken or
incomplete validation policy.

#### `GeoVectorTools.match_wikipedia.execute_cli`

```python
execute_cli(args: argparse.Namespace) -> int | None
```

Execute the operation with parsed arguments and return its original status.

#### `GeoVectorTools.match_wikipedia.expand_category_graph`

```python
expand_category_graph(direct_qids: Iterable[str], category_cache: dict[str, dict[str, object]]) -> Tuple[Set[str], Set[str]]
```

Return (all reachable QIDs, ancestors-only QIDs) through recursive P279.

#### `GeoVectorTools.match_wikipedia.load_validation_config`

```python
load_validation_config(config_path: Path, map_category: str) -> dict[str, object]
```

Load defaults plus the selected map category's validation policy.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`config_path` | <code>[Path](#pathlib.Path)</code> | Path to the YAML validation configuration file. | *required*
`map_category` | <code>[str](#str)</code> | Map category whose validation rules should be loaded. | *required*

**Returns:**

Type | Description
---- | -----------
<code>[dict](#dict)[[str](#str), [object](#object)]</code> | Resolved validation policy with defaults merged into the selected
<code>[dict](#dict)[[str](#str), [object](#object)]</code> | category.

**Raises:**

Type | Description
---- | -----------
<code>[FileNotFoundError](#FileNotFoundError)</code> | If the validation configuration file does not exist.
<code>[ValueError](#ValueError)</code> | If the validation configuration is missing required sections or contains invalid values.

#### `GeoVectorTools.match_wikipedia.log_reason_breakdown`

```python
log_reason_breakdown(diagnostic_df: pd.DataFrame, state: str) -> None
```

Log validation-reason counts for one aggregate validation state.

#### `GeoVectorTools.match_wikipedia.log_validation_policy`

```python
log_validation_policy(rules: dict[str, object], category_cache: dict[str, dict[str, object]]) -> None
```

Log the effective validation policy for the selected map category.

#### `GeoVectorTools.match_wikipedia.save_unmatched_category_breakdown`

```python
save_unmatched_category_breakdown(diagnostic_df: pd.DataFrame, category_cache: dict[str, dict[str, object]], output_path: Path) -> None
```

Save direct Wikidata P31 categories not covered by validation rules.

Only rows whose validation result is ``CATEGORY_NOT_MATCHED`` are included.
Each direct P31 value is counted once per feature. The resulting CSV is
intended to help build or extend validation policy for a map category.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`diagnostic_df` | <code>[DataFrame](#pandas.DataFrame)</code> | Full validation diagnostics. | *required*
`category_cache` | <code>[dict](#dict)[[str](#str), [dict](#dict)[[str](#str), [object](#object)]]</code> | Wikidata category metadata keyed by QID. | *required*
`output_path` | <code>[Path](#pathlib.Path)</code> | Destination CSV path. | *required*

#### `GeoVectorTools.match_wikipedia.strip_summary_boilerplate`

```python
strip_summary_boilerplate(summary: object, item_name: str, stop_words) -> str
```

Build descriptive text for downstream lexical models.

The feature's own name is removed from each sentence to reduce entity-name
memorization. Entire sentences are then discarded when they are dominated by
common Wikipedia placename boilerplate:

- census/estimated population statements;
- simple administrative location statements such as
  "is a city in Los Angeles County, California, United States.";
- generic elevation fragments such as "at an elevation of 348 feet (106 m)".

Location sentences containing additional descriptive geography are intentionally
retained unless they match the narrow administrative-location pattern. Stop
words are then filtered out to emphasize lexical core terms.

#### `GeoVectorTools.match_wikipedia.validate_category`

```python
validate_category(instance_of: List[str], sub_category: str, rules: dict[str, object], category_cache: dict[str, dict[str, object]]) -> Tuple[str, str, List[str], List[str], Set[str], Set[str]]
```

Validate direct P31 values plus their recursive P279 ancestors.

#### `GeoVectorTools.match_wikipedia.validate_collected_data`

```python
validate_collected_data(wikipedia_entry: WikipediaEntry, wikidata_entry: WikidataEntry | None) -> Tuple[bool, str]
```

Check raw cache completeness required for trusted enrichment.

### `GeoVectorTools.normalize_units`

**Functions:**

Name | Description
---- | -----------
[`normalize_units`](#GeoVectorTools.normalize_units.normalize_units) | Parse a tag value string and attempt to convert it to a float.
[`to_meters`](#GeoVectorTools.normalize_units.to_meters) | Convert a string value to meters. Handles unit-suffixed values and numeric ranges.
[`to_minutes`](#GeoVectorTools.normalize_units.to_minutes) | Convert a string value to minutes. Handles input with units "minutes" or "hours".

#### `GeoVectorTools.normalize_units.normalize_units`

```python
normalize_units(val: str) -> Optional[float]
```

Parse a tag value string and attempt to convert it to a float.
Normalizes values with units:
   distance units are converted to meters
   time units are converted to minutes

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`val` | <code>[str](#str)</code> | Input tag value string. | *required*

**Returns:**

Type | Description
---- | -----------
<code>[Optional](#typing.Optional)[[float](#float)]</code> | Optional[float]: Numeric value in standard units (meters or minutes), or None if
<code>[Optional](#typing.Optional)[[float](#float)]</code> | unparseable.

#### `GeoVectorTools.normalize_units.to_meters`

```python
to_meters(val: str, allow_multiple = True) -> Optional[float]
```

Convert a string value to meters. Handles unit-suffixed values and numeric ranges.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`val` | <code>[str](#str)</code> | The value to convert to meters. | *required*
`allow_multiple` | <code>[bool](#bool)</code> | If True, allows multiple numeric values/ranges and averages them. | <code>True</code>

**Returns:**

Type | Description
---- | -----------
<code>[Optional](#typing.Optional)[[float](#float)]</code> | Optional[float]: The average value in meters, or None if the input cannot be parsed.

#### `GeoVectorTools.normalize_units.to_minutes`

```python
to_minutes(val: str) -> Optional[float]
```

Convert a string value to minutes. Handles input with units "minutes" or "hours".

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`val` | <code>[str](#str)</code> | A string representing a duration. | *required*

**Returns:**

Type | Description
---- | -----------
<code>[Optional](#typing.Optional)[[float](#float)]</code> | Optional[float]: Duration converted to minutes, or None if parsing fails.

### `GeoVectorTools.osm_data`

**Classes:**

Name | Description
---- | -----------
[`OSMData`](#GeoVectorTools.osm_data.OSMData) | Extract configured source attributes from OSM elements into a base CSV.

#### `GeoVectorTools.osm_data.OSMData`

```python
OSMData(configuration, file_paths: dict, debug_nodes: List[str], alternate_name = None)
```

Extract configured source attributes from OSM elements into a base CSV.

The ``features`` configuration determines which OSM tags are extracted.
Source values may be normalized and significant tags counted. This class
does not discover, validate, or merge downstream enrichment CSVs.

**Functions:**

Name | Description
---- | -----------
[`extract_features`](#GeoVectorTools.osm_data.OSMData.extract_features) | Extracts feature values for an OSM node and appends results to internal list.
[`node_dbg`](#GeoVectorTools.osm_data.OSMData.node_dbg) | Logs debug messages for selected nodes.
[`output_features`](#GeoVectorTools.osm_data.OSMData.output_features) | Writes source-derived feature rows to a CSV file.

**Attributes:**

Name | Type | Description
---- | ---- | -----------
[`feature_data`](#GeoVectorTools.osm_data.OSMData.feature_data) |  | Returns the in-memory list of extracted feature dictionaries.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`configuration` | <code>[dict](#dict)</code> | Parsed YAML configuration. | *required*
`file_paths` | <code>[dict](#dict)</code> | Dictionary of file paths used in the pipeline. | *required*
`debug_nodes` | <code>[List](#typing.List)[[str](#str)]</code> | List of node IDs for verbose output. | *required*

##### `GeoVectorTools.osm_data.OSMData.feature_data`

```python
feature_data
```

Returns the in-memory list of extracted feature dictionaries.

##### `GeoVectorTools.osm_data.OSMData.extract_features`

```python
extract_features(n: osmium.osm.Node, osm_category: str, sub_category) -> None
```

Extracts feature values for an OSM node and appends results to internal list.
    The value of the feature is added if mode is MODE_FEATURE_VALUE.  The value
    may be normalized.
    Otherwise, the "presence" value is appended (e.g. 1.0 if item is present).

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`n` | <code>[Node](#osmium.osm.Node)</code> | The OSM node object. | *required*
`osm_category` | <code>[str](#str)</code> | OSMCategory derived from matching tag in `output_tag`. (e.g. | *required*
`sub_category` | <code>[str](#str)</code> | SubCategory derived from matching tag in `output_tag`. (e.g. Peak) | *required*

##### `GeoVectorTools.osm_data.OSMData.node_dbg`

```python
node_dbg(osm_id: str, msg: str)
```

Logs debug messages for selected nodes.

##### `GeoVectorTools.osm_data.OSMData.output_features`

```python
output_features(filepath: Path) -> None
```

Writes source-derived feature rows to a CSV file.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`filepath` | <code>[Path](#pathlib.Path)</code> | Output file path. | *required*

### `GeoVectorTools.osm_gpkg_reclassify`

Classify OSM GeoPackage polygons into ordered, named thematic layers.

Each source feature is inspected once. The first matching class owns it;
area rejection does not fall through to another class. Empty layers are valid.
Attributes are preserved; theme_value is added. Optional per-class Chaikin
smoothing rounds polygon boundaries after area filtering. Optional topology-preserving
simplification removes redundant vertices after smoothing. Invalid input or
output geometry is repaired using Shapely when possible; unsuccessful
generalization is reported and falls back without dropping features.

**Classes:**

Name | Description
---- | -----------
[`Rule`](#GeoVectorTools.osm_gpkg_reclassify.Rule) | Compiled class with independent tag and area predicates.

**Functions:**

Name | Description
---- | -----------
[`add_cli_arguments`](#GeoVectorTools.osm_gpkg_reclassify.add_cli_arguments) | Register operation-specific command-line arguments.
[`classify`](#GeoVectorTools.osm_gpkg_reclassify.classify) | Stream features and atomically publish a multilayer GeoPackage.
[`execute_cli`](#GeoVectorTools.osm_gpkg_reclassify.execute_cli) | Execute the operation with parsed arguments and return its original status.
[`export_water`](#GeoVectorTools.osm_gpkg_reclassify.export_water) | Publish selected classified layers as one water layer for depth tools.
[`osm_tags`](#GeoVectorTools.osm_gpkg_reclassify.osm_tags) | Read GDAL HSTORE other_tags plus dedicated OSM fields.
[`safe_chaikin_smooth`](#GeoVectorTools.osm_gpkg_reclassify.safe_chaikin_smooth) | Generalize a polygon with Shapely repair and schema-safe fallback.

#### `GeoVectorTools.osm_gpkg_reclassify.Rule`

```python
Rule(name: str, value: int, predicate: MatchRule, min_area_m2: float, exemptions: tuple[AttributeTest, ...], chaikin_iterations: int = 0, simplify_tolerance_m: float = 0.0, chaikin_ratio: float = DEFAULT_CHAIKIN_RATIO) -> None
```

Compiled class with independent tag and area predicates.

**Functions:**

Name | Description
---- | -----------
[`from_mapping`](#GeoVectorTools.osm_gpkg_reclassify.Rule.from_mapping) | Compile a validated category using the shared expression language.
[`matches`](#GeoVectorTools.osm_gpkg_reclassify.Rule.matches) | Evaluate the shared include, require and exclude predicates.

##### `GeoVectorTools.osm_gpkg_reclassify.Rule.from_mapping`

```python
from_mapping(entry: Mapping) -> Rule
```

Compile a validated category using the shared expression language.

##### `GeoVectorTools.osm_gpkg_reclassify.Rule.matches`

```python
matches(tags: Mapping[str, str]) -> bool
```

Evaluate the shared include, require and exclude predicates.

#### `GeoVectorTools.osm_gpkg_reclassify.add_cli_arguments`

```python
add_cli_arguments(parser: argparse.ArgumentParser) -> None
```

Register operation-specific command-line arguments.

#### `GeoVectorTools.osm_gpkg_reclassify.classify`

```python
classify(source: Path, output: Path, layer: str, rules: list[Rule]) -> dict
```

Stream features and atomically publish a multilayer GeoPackage.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`source` | <code>[Path](#pathlib.Path)</code> | Existing polygon GeoPackage. | *required*
`output` | <code>[Path](#pathlib.Path)</code> | Destination GeoPackage, replaced only on success. | *required*
`layer` | <code>[str](#str)</code> | Source polygon layer name. | *required*
`rules` | <code>[list](#list)[[Rule](#GeoVectorTools.osm_gpkg_reclassify.Rule)]</code> | Ordered compiled rules. | *required*

**Returns:**

Type | Description
---- | -----------
<code>[dict](#dict)</code> | Counts for all classes, rejected areas and unmatched features.

#### `GeoVectorTools.osm_gpkg_reclassify.execute_cli`

```python
execute_cli(args: argparse.Namespace) -> int | None
```

Execute the operation with parsed arguments and return its original status.

#### `GeoVectorTools.osm_gpkg_reclassify.export_water`

```python
export_water(source: Path, output: Path, *, layers: Sequence[str] = PERMANENT_WATER_LAYERS, disabled: bool = False) -> int
```

Publish selected classified layers as one water layer for depth tools.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`source` | <code>[Path](#pathlib.Path)</code> | Classified GeoPackage containing the selected layers. | *required*
`output` | <code>[Path](#pathlib.Path)</code> | Destination GeoPackage with a single layer named water. | *required*
`layers` | <code>[Sequence](#collections.abc.Sequence)[[str](#str)]</code> | Ordered source layer names to export. | <code>[PERMANENT_WATER_LAYERS](#GeoVectorTools.osm_gpkg_reclassify.PERMANENT_WATER_LAYERS)</code>
`disabled` | <code>[bool](#bool)</code> | Write an empty layer instead of copying features. | <code>False</code>

**Returns:**

Type | Description
---- | -----------
<code>[int](#int)</code> | Number of exported polygons.

#### `GeoVectorTools.osm_gpkg_reclassify.osm_tags`

```python
osm_tags(properties: Mapping) -> dict[str, str]
```

Read GDAL HSTORE other_tags plus dedicated OSM fields.

#### `GeoVectorTools.osm_gpkg_reclassify.safe_chaikin_smooth`

```python
safe_chaikin_smooth(geom, *, iterations: int, target_geom_type: str, simplify_tolerance: float = 0.0, ratio: float = DEFAULT_CHAIKIN_RATIO)
```

Generalize a polygon with Shapely repair and schema-safe fallback.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`geom` |  | Original polygon or multipolygon. | *required*
`iterations` | <code>[int](#int)</code> | Corner-cutting passes, zero disables smoothing. | *required*
`target_geom_type` | <code>[str](#str)</code> | Fiona output layer geometry type. | *required*
`simplify_tolerance` | <code>[float](#float)</code> | Nonnegative simplification distance in CRS units. | <code>0.0</code>
`ratio` | <code>[float](#float)</code> | Corner-cutting fraction, strictly between zero and 0.5. | <code>[DEFAULT_CHAIKIN_RATIO](#GeoVectorTools.osm_gpkg_reclassify.DEFAULT_CHAIKIN_RATIO)</code>

**Returns:**

Type | Description
---- | -----------
 | Tuple of geometry, status, and explanatory warning text (if applicable).
 | Status is unchanged, ok, repaired or fallback. A fallback retains the
 | last valid compatible pre-smoothing geometry, or the original feature.

**Raises:**

Type | Description
---- | -----------
<code>[ValueError](#ValueError)</code> | If the generalization options are invalid.

### `GeoVectorTools.osm_handler`

**Classes:**

Name | Description
---- | -----------
[`OSMHandler`](#GeoVectorTools.osm_handler.OSMHandler) | Osmium handler for filtering OSM data and extracting fields based on config.

#### `GeoVectorTools.osm_handler.OSMHandler`

```python
OSMHandler(osm_data: OSMData, configuration)
```

Bases: <code>[SimpleHandler](#osmium.SimpleHandler)</code>

Osmium handler for filtering OSM data and extracting fields based on config.

### `GeoVectorTools.osm_reclassify_schema`

Dependency-light schema for ordered OSM vector reclassification.

**Classes:**

Name | Description
---- | -----------
[`TagTest`](#GeoVectorTools.osm_reclassify_schema.TagTest) | A literal OSM tag test; absent keys never match, including inequality.

**Functions:**

Name | Description
---- | -----------
[`validate_osm_reclassify_config`](#GeoVectorTools.osm_reclassify_schema.validate_osm_reclassify_config) | Return a structurally and semantically validated configuration.
[`validate_osm_reclassify_semantics`](#GeoVectorTools.osm_reclassify_schema.validate_osm_reclassify_semantics) | Check class uniqueness, literal tag syntax and finite area thresholds.

#### `GeoVectorTools.osm_reclassify_schema.TagTest`

```python
TagTest(key: str, values: tuple[str, ...] = (), negate: bool = False) -> None
```

A literal OSM tag test; absent keys never match, including inequality.

**Functions:**

Name | Description
---- | -----------
[`matches`](#GeoVectorTools.osm_reclassify_schema.TagTest.matches) | Return whether the key is present and its value satisfies the test.
[`parse`](#GeoVectorTools.osm_reclassify_schema.TagTest.parse) | Parse key, key=value1,value2, or key!=value1,value2.

##### `GeoVectorTools.osm_reclassify_schema.TagTest.matches`

```python
matches(tags: Mapping[str, str]) -> bool
```

Return whether the key is present and its value satisfies the test.

##### `GeoVectorTools.osm_reclassify_schema.TagTest.parse`

```python
parse(expression: str) -> TagTest
```

Parse key, key=value1,value2, or key!=value1,value2.

#### `GeoVectorTools.osm_reclassify_schema.validate_osm_reclassify_config`

```python
validate_osm_reclassify_config(config: Mapping[str, Any]) -> dict[str, Any]
```

Return a structurally and semantically validated configuration.

#### `GeoVectorTools.osm_reclassify_schema.validate_osm_reclassify_semantics`

```python
validate_osm_reclassify_semantics(config: Mapping[str, Any]) -> None
```

Check class uniqueness, literal tag syntax and finite area thresholds.

### `GeoVectorTools.osm_to_gpkg`

Extract OSM features into one or more validated GeoPackage layers.

OSM selection uses repeatable ``--include`` and ``--exclude`` expressions from
``osmium tags-filter``. Polygon-area filtering can exempt features matching
explicit ``--area-exempt-tag KEY=VALUE`` arguments. Exemptions are OR matches.

**Examples:**

High-resolution water extraction::

    osm-to-gpkg input.osm.pbf water.gpkg             --layer multipolygons --name water --t-srs EPSG:3857             --include a/natural=water --include a/waterway=riverbank             --include a/landuse=reservoir             --exclude a/intermittent=yes --exclude 'a/seasonal!=no'             --min-area-m2 20000             --area-exempt-tag waterway=riverbank             --area-exempt-tag water=river

Low-resolution profile: bypass OSM extraction while producing the same
downstream layer contract (a valid empty GeoPackage)::

    osm-to-gpkg input.osm.pbf water.gpkg             --name water --t-srs EPSG:3857 --empty-layer MultiPolygon

``--empty-layer`` does not read the input OSM path or invoke Osmium/OGR.
It writes a valid GeoPackage containing zero features of the requested
geometry type and CRS; the existing destination is replaced on success.

Requires Osmium and ogr2ogr on PATH for extraction, and Fiona, Shapely and
PyProj for GeoPackage processing. Geometry repair is enabled by default.

**Classes:**

Name | Description
---- | -----------
[`ConversionError`](#GeoVectorTools.osm_to_gpkg.ConversionError) | An actionable extraction or conversion failure.

**Functions:**

Name | Description
---- | -----------
[`add_cli_arguments`](#GeoVectorTools.osm_to_gpkg.add_cli_arguments) | Register operation-specific command-line arguments.
[`convert_osm_to_gpkg`](#GeoVectorTools.osm_to_gpkg.convert_osm_to_gpkg) | Extract a source layer or create an intentionally empty GeoPackage.
[`create_empty_geopackage`](#GeoVectorTools.osm_to_gpkg.create_empty_geopackage) | Create an empty, CRS-defined GeoPackage layer without reading OSM input.
[`execute_cli`](#GeoVectorTools.osm_to_gpkg.execute_cli) | Execute the operation with parsed arguments and return its original status.
[`matches_area_exemption`](#GeoVectorTools.osm_to_gpkg.matches_area_exemption) | Return whether a feature matches any configured area-filter exemption.
[`parse_area_exempt_tags`](#GeoVectorTools.osm_to_gpkg.parse_area_exempt_tags) | Parse explicit KEY=VALUE exemptions, rejecting malformed expressions.
[`remove_small_polygons`](#GeoVectorTools.osm_to_gpkg.remove_small_polygons) | Delete polygons below an area threshold unless they match exempt tags.
[`run_command`](#GeoVectorTools.osm_to_gpkg.run_command) | Run an external command with a heartbeat when the tool is silent.
[`validate_geopackage`](#GeoVectorTools.osm_to_gpkg.validate_geopackage) | Validate the layer, geometries, and declared geometry type before publishing.

#### `GeoVectorTools.osm_to_gpkg.ConversionError`

Bases: <code>[Exception](#Exception)</code>

An actionable extraction or conversion failure.

#### `GeoVectorTools.osm_to_gpkg.add_cli_arguments`

```python
add_cli_arguments(parser: argparse.ArgumentParser) -> None
```

Register operation-specific command-line arguments.

#### `GeoVectorTools.osm_to_gpkg.convert_osm_to_gpkg`

```python
convert_osm_to_gpkg(args: argparse.Namespace) -> int
```

Extract a source layer or create an intentionally empty GeoPackage.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`args` | <code>[Namespace](#argparse.Namespace)</code> | Parsed command-line options. | *required*

**Returns:**

Type | Description
---- | -----------
<code>[int](#int)</code> | Number of extracted features, or zero for an empty layer.

**Raises:**

Type | Description
---- | -----------
<code>[ConversionError](#GeoVectorTools.osm_to_gpkg.ConversionError)</code> | When input, configuration, validation, or conversion fails.

#### `GeoVectorTools.osm_to_gpkg.create_empty_geopackage`

```python
create_empty_geopackage(path: Path, layer: str, crs: str, geometry_type: str) -> None
```

Create an empty, CRS-defined GeoPackage layer without reading OSM input.

Include common OSM fields for downstream readers. The caller writes to a
provisional location and publishes the file only after successful creation.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`path` | <code>[Path](#pathlib.Path)</code> | Provisional GeoPackage destination. | *required*
`layer` | <code>[str](#str)</code> | Output layer name. | *required*
`crs` | <code>[str](#str)</code> | Output coordinate reference system. | *required*
`geometry_type` | <code>[str](#str)</code> | Fiona geometry type for the empty layer. | *required*

#### `GeoVectorTools.osm_to_gpkg.execute_cli`

```python
execute_cli(args: argparse.Namespace) -> int | None
```

Execute the operation with parsed arguments and return its original status.

#### `GeoVectorTools.osm_to_gpkg.matches_area_exemption`

```python
matches_area_exemption(properties: dict, exempt_tags: tuple[tuple[str, str], ...]) -> bool
```

Return whether a feature matches any configured area-filter exemption.

GDAL OSM places common tags in named columns and others in ``other_tags``
as ``"key"=>"value"`` pairs. The caller chooses all exemption tags; this
generic matcher has no knowledge of water or river feature types.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`properties` | <code>[dict](#dict)</code> | OSM feature properties from Fiona. | *required*
`exempt_tags` | <code>[tuple](#tuple)[[tuple](#tuple)[[str](#str), [str](#str)], ...]</code> | OR-combined key/value comparisons. | *required*

**Returns:**

Type | Description
---- | -----------
<code>[bool](#bool)</code> | True when at least one exemption matches a feature property.

#### `GeoVectorTools.osm_to_gpkg.parse_area_exempt_tags`

```python
parse_area_exempt_tags(expressions: list[str]) -> tuple[tuple[str, str], ...]
```

Parse explicit KEY=VALUE exemptions, rejecting malformed expressions.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`expressions` | <code>[list](#list)[[str](#str)]</code> | Repeatable CLI tag tests; any matching test exempts a polygon. | *required*

**Returns:**

Type | Description
---- | -----------
<code>[tuple](#tuple)[[tuple](#tuple)[[str](#str), [str](#str)], ...]</code> | Tuple of (key, value) tests with their original case preserved.

**Raises:**

Type | Description
---- | -----------
<code>[ConversionError](#GeoVectorTools.osm_to_gpkg.ConversionError)</code> | If a tag test lacks a nonempty key or value.

#### `GeoVectorTools.osm_to_gpkg.remove_small_polygons`

```python
remove_small_polygons(path: Path, layer: str, min_area_m2: float, exempt_tags: tuple[tuple[str, str], ...]) -> tuple[int, int, int]
```

Delete polygons below an area threshold unless they match exempt tags.

OGR has already assembled multipolygon relations. Areas include holes and
disjoint components and are computed in EPSG:6933, even for a source layer
in EPSG:3857. Original GeoPackage FIDs are retained for downstream joins.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`path` | <code>[Path](#pathlib.Path)</code> | Existing GeoPackage to modify in place. | *required*
`layer` | <code>[str](#str)</code> | Polygon layer name. | *required*
`min_area_m2` | <code>[float](#float)</code> | Minimum equal-area polygon size in square meters. | *required*
`exempt_tags` | <code>[tuple](#tuple)[[tuple](#tuple)[[str](#str), [str](#str)], ...]</code> | OR-combined key/value exemptions, independent of feature type. | *required*

**Returns:**

Type | Description
---- | -----------
<code>[tuple](#tuple)[[int](#int), [int](#int), [int](#int)]</code> | Tuple of (processed, retained, removed) feature counts.

#### `GeoVectorTools.osm_to_gpkg.run_command`

```python
run_command(command: list[str], operation: str) -> None
```

Run an external command with a heartbeat when the tool is silent.

Child stdout/stderr remain visible. The heartbeat provides progress during
otherwise silent external commands.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`command` | <code>[list](#list)[[str](#str)]</code> | Executable and argv tokens without shell interpretation. | *required*
`operation` | <code>[str](#str)</code> | Human-readable processing stage shown in logs. | *required*

**Raises:**

Type | Description
---- | -----------
<code>[ConversionError](#GeoVectorTools.osm_to_gpkg.ConversionError)</code> | If the command cannot start or exits unsuccessfully.

#### `GeoVectorTools.osm_to_gpkg.validate_geopackage`

```python
validate_geopackage(path: Path, layer: str, *, require_valid: bool = True, allow_empty: bool = False) -> int
```

Validate the layer, geometries, and declared geometry type before publishing.

With ``--no-make-valid``, invalid source topology is allowed for debugging,
but missing, empty, or wrong-type geometries are always rejected.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`path` | <code>[Path](#pathlib.Path)</code> | Provisional GeoPackage file to inspect. | *required*
`layer` | <code>[str](#str)</code> | Expected feature layer name. | *required*
`require_valid` | <code>[bool](#bool)</code> | Whether to reject geometries with invalid topology. | <code>True</code>
`allow_empty` | <code>[bool](#bool)</code> | Whether an existing layer may contain zero features. | <code>False</code>

**Returns:**

Type | Description
---- | -----------
<code>[int](#int)</code> | Number of validly present features.

**Raises:**

Type | Description
---- | -----------
<code>[ConversionError](#GeoVectorTools.osm_to_gpkg.ConversionError)</code> | When the output fails structural or geometry validation.

### `GeoVectorTools.parse_smithsonian`

Convert Smithsonian Global Volcanism Program KML placemarks to CSV.

The source is the Quaternary Volcanoes KML supplied by the Smithsonian GVP:
https://volcano.si.edu/ge/PlacemarkLinks.cfm

python parse_smithsonian.py   data/external/GVP_volcanoes.kml   data/external/gvp_volcanoes.csv

**Functions:**

Name | Description
---- | -----------
[`main`](#GeoVectorTools.parse_smithsonian.main) | Run the Smithsonian KML-to-CSV converter.
[`parse_kml`](#GeoVectorTools.parse_smithsonian.parse_kml) | Extract volcano attributes from a Smithsonian KML document.
[`write_csv`](#GeoVectorTools.parse_smithsonian.write_csv) | Write records to CSV, replacing the destination only after success.

#### `GeoVectorTools.parse_smithsonian.main`

```python
main(argv: list[str] | None = None) -> int
```

Run the Smithsonian KML-to-CSV converter.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`argv` | <code>[list](#list)[[str](#str)] \| None</code> | Optional command-line arguments for testing. | <code>None</code>

**Returns:**

Type | Description
---- | -----------
<code>[int](#int)</code> | Process exit code: zero on success, one on failure.

#### `GeoVectorTools.parse_smithsonian.parse_kml`

```python
parse_kml(input_path: Path) -> list[dict]
```

Extract volcano attributes from a Smithsonian KML document.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`input_path` | <code>[Path](#pathlib.Path)</code> | Path to the Smithsonian GVP KML file. | *required*

**Returns:**

Type | Description
---- | -----------
<code>[list](#list)[[dict](#dict)]</code> | Volcano attribute dictionaries in source order.

**Raises:**

Type | Description
---- | -----------
<code>[ValueError](#ValueError)</code> | If the input is not a usable KML document.
<code>[OSError](#OSError)</code> | If the input cannot be read.

#### `GeoVectorTools.parse_smithsonian.write_csv`

```python
write_csv(output_path: Path, records: list[dict]) -> None
```

Write records to CSV, replacing the destination only after success.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`output_path` | <code>[Path](#pathlib.Path)</code> | Destination CSV file. | *required*
`records` | <code>[list](#list)[[dict](#dict)]</code> | Parsed volcano records. | *required*

### `GeoVectorTools.piecewise_score`

**Functions:**

Name | Description
---- | -----------
[`calculate_piecewise_score`](#GeoVectorTools.piecewise_score.calculate_piecewise_score) | Translates a raw input metric into a quality score via piecewise linear interpolation.
[`prepare_and_validate_curve`](#GeoVectorTools.piecewise_score.prepare_and_validate_curve) | Sorts and validates the metric score curve configuration.

#### `GeoVectorTools.piecewise_score.calculate_piecewise_score`

```python
calculate_piecewise_score(value: float, curve_config: List[Dict[str, float]]) -> float
```

Translates a raw input metric into a quality score via piecewise linear interpolation.

This function implements a configurable utility curve, mapping any continuous
input value (like distance, population, etc.) to a quality score. The curve
is defined by a list of segments, where each segment specifies a linear
score transition between a start and end value.

This function is a powerful tool to translate a raw, continuous metric (like distance,
population, or article
length) into a more meaningful **"quality score"** that reflects human judgment and complex
non-linear
relationships.

Use this function when a simple linear scaling (`value * coefficient`) is insufficient to
capture the true
importance of a feature.

The function finds the correct segment for the input value and then
calculates the score by linearly interpolating between that segment's
start and end scores.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`value` | <code>[float](#float)</code> | The raw metric value to be scored. | *required*
`curve_config` | <code>[List](#typing.List)[[Dict](#typing.Dict)[[str](#str), [float](#float)]]</code> | A list of dictionaries, where each dict defines a segment of the scoring curve. The list must be pre-sorted by 'end_value'. Each dict should contain 'end_value', 'start_score', and 'end_score'. | *required*

**Returns:**

Name | Type | Description
---- | ---- | -----------
`float` | <code>[float](#float)</code> | The calculated quality score. Returns 0 if the value falls beyond the final segment.

#### `GeoVectorTools.piecewise_score.prepare_and_validate_curve`

```python
prepare_and_validate_curve(curve_config: List[Dict[str, float]]) -> List[Dict[str, float]]
```

Sorts and validates the metric score curve configuration.

This function performs two critical operations:
1.  It sorts the curve segments based on their 'end_value' to ensure they
    are in the correct processing order.
2.  It validates the now-sorted curve to ensure it is logically consistent
    (i.e., contains no duplicate or non-increasing 'end_value's).

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`curve_config` | <code>[List](#typing.List)[[Dict](#typing.Dict)[[str](#str), [float](#float)]]</code> | The raw list of segment dictionaries from the YAML file. | *required*

**Returns:**

Type | Description
---- | -----------
<code>[List](#typing.List)[[Dict](#typing.Dict)[[str](#str), [float](#float)]]</code> | The sorted and validated list of segment dictionaries, ready for use.

**Raises:**

Type | Description
---- | -----------
<code>[ValueError](#ValueError)</code> | If the configuration contains duplicate or non-increasing         'end_value's.

### `GeoVectorTools.publish_osm`

Publishes a classified OSM file to a PostGIS database using osm2pgsql.

This script acts as a safe and robust wrapper around the `osm2pgsql` command-line
tool. It is designed to be called from an automated build system.

**Classes:**

Name | Description
---- | -----------
[`CartoPublisher`](#GeoVectorTools.publish_osm.CartoPublisher) | Orchestrates the osm2pgsql database import process.

**Functions:**

Name | Description
---- | -----------
[`add_cli_arguments`](#GeoVectorTools.publish_osm.add_cli_arguments) | Register operation-specific command-line arguments.
[`execute_cli`](#GeoVectorTools.publish_osm.execute_cli) | Execute the operation with parsed arguments and return its original status.
[`setup_logger`](#GeoVectorTools.publish_osm.setup_logger) | Initializes and configures the logger for the script.

#### `GeoVectorTools.publish_osm.CartoPublisher`

```python
CartoPublisher(carto_dir: Path, logger: logging.Logger)
```

Orchestrates the osm2pgsql database import process.

**Functions:**

Name | Description
---- | -----------
[`publish`](#GeoVectorTools.publish_osm.CartoPublisher.publish) | Changes to the Carto directory and runs the osm2pgsql import command.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`carto_dir` | <code>[Path](#pathlib.Path)</code> | The path to the 'openstreetmap-carto' project directory, which contains the `.lua` style file. | *required*
`logger` | <code>[Logger](#logging.Logger)</code> | A configured logger for output. | *required*

##### `GeoVectorTools.publish_osm.CartoPublisher.publish`

```python
publish(osm_file_path: Path)
```

Changes to the Carto directory and runs the osm2pgsql import command.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`osm_file_path` | <code>[Path](#pathlib.Path)</code> | The path to the classified OSM PBF file to import. | *required*

**Raises:**

Type | Description
---- | -----------
<code>[FileNotFoundError](#FileNotFoundError)</code> | If the carto_dir or osm_file_path do not exist.
<code>[RuntimeError](#RuntimeError)</code> | If the osm2pgsql command fails.

#### `GeoVectorTools.publish_osm.add_cli_arguments`

```python
add_cli_arguments(parser: argparse.ArgumentParser) -> None
```

Register operation-specific command-line arguments.

#### `GeoVectorTools.publish_osm.execute_cli`

```python
execute_cli(args: argparse.Namespace) -> int | None
```

Execute the operation with parsed arguments and return its original status.

#### `GeoVectorTools.publish_osm.setup_logger`

```python
setup_logger(level: int) -> logging.Logger
```

Initializes and configures the logger for the script.

### `GeoVectorTools.render_lake_depth`

Render synthetic lake depths as shaded, transparent water colors.

Turn a synthetic bathymetry raster into an RGBA map layer. Configure the
shallow and deep colors, their transition through the water column, and
opacity to create subtle or dramatic lake-depth effects. Optional shoreline
feathering softens lake edges; separate river styling keeps narrow waterways
legible at map scale.

This is cartographic styling of synthetic depth, not measured bathymetry.
The input depth raster can be reused with different colors and settings
without regenerating the underlying lake basins.

<details class="technical" open markdown="1">
<summary>Technical</summary>

Depth maps to an RGB/alpha gradient using a power curve. NoData and
non-water pixels are transparent. The output is a georeferenced RGBA
GeoTIFF processed in blocks.

</details>

**Functions:**

Name | Description
---- | -----------
[`add_cli_arguments`](#GeoVectorTools.render_lake_depth.add_cli_arguments) | Register operation-specific command-line arguments.
[`colorize`](#GeoVectorTools.render_lake_depth.colorize) | Convert depth values to a transparent, colorized water raster.
[`execute_cli`](#GeoVectorTools.render_lake_depth.execute_cli) | Execute the operation with parsed arguments and return its original status.
[`map_depth_to_gradient`](#GeoVectorTools.render_lake_depth.map_depth_to_gradient) | Map water depth to a nonlinear shallow-to-deep color position.
[`parse_alpha`](#GeoVectorTools.render_lake_depth.parse_alpha) | Parse an opacity value between 0 and 255.
[`parse_rgb`](#GeoVectorTools.render_lake_depth.parse_rgb) | Parse a cartographic RGB color from hex or comma-separated values.
[`render`](#GeoVectorTools.render_lake_depth.render) | Colorize a synthetic depth raster for use as a water overlay.
[`render_rivers`](#GeoVectorTools.render_lake_depth.render_rivers) | Make narrow river polygons more visible in the water overlay.
[`shoreline_edge_factor`](#GeoVectorTools.render_lake_depth.shoreline_edge_factor) | Soften water opacity gradually inward from the shoreline.

#### `GeoVectorTools.render_lake_depth.add_cli_arguments`

```python
add_cli_arguments(parser: argparse.ArgumentParser) -> None
```

Register operation-specific command-line arguments.

#### `GeoVectorTools.render_lake_depth.colorize`

```python
colorize(depth: np.ma.MaskedArray, rgb_0m: tuple[int, int, int], rgb_deep: tuple[int, int, int], deep_at: float, gamma: float, alpha_0m: int = 150, alpha_deep: int = 255, edge_factor: np.ndarray | None = None) -> np.ndarray
```

Convert depth values to a transparent, colorized water raster.

<details class="technical" open markdown="1">
<summary>Technical</summary>

Produces a uint8 RGBA array arranged as four bands, preserving
transparency outside valid water cells.

</details>

#### `GeoVectorTools.render_lake_depth.execute_cli`

```python
execute_cli(args: argparse.Namespace) -> int | None
```

Execute the operation with parsed arguments and return its original status.

#### `GeoVectorTools.render_lake_depth.map_depth_to_gradient`

```python
map_depth_to_gradient(values: np.ndarray, valid: np.ndarray, deep_at: float, gamma: float) -> np.ndarray
```

Map water depth to a nonlinear shallow-to-deep color position.

A gamma greater than one favors the shallow color across more of the lake;
a gamma below one makes the deep color appear sooner.

<details class="technical" open markdown="1">
<summary>Technical</summary>

Clamps depth divided by ``deep_at`` to 0–1 and raises it to ``gamma``.

</details>

#### `GeoVectorTools.render_lake_depth.parse_alpha`

```python
parse_alpha(value: str) -> int
```

Parse an opacity value between 0 and 255.

<details class="technical" open markdown="1">
<summary>Technical</summary>

Zero is transparent; 255 is opaque.

</details>

#### `GeoVectorTools.render_lake_depth.parse_rgb`

```python
parse_rgb(value: str) -> tuple[int, int, int]
```

Parse a cartographic RGB color from hex or comma-separated values.

<details class="technical" open markdown="1">
<summary>Technical</summary>

Accepts ``#RRGGBB`` or three integers from 0 to 255.

</details>

#### `GeoVectorTools.render_lake_depth.render`

```python
render(input_path: Path, output_path: Path, rgb_0m: tuple[int, int, int], rgb_deep: tuple[int, int, int], deep_at: float, gamma: float, alpha_0m: int = 150, alpha_deep: int = 255, progress: bool = True, edge_ramp_px: float = 0.0, river_width_px: float = 0.0, river_alpha: int = 235, river_rgb: tuple[int, int, int] = (38, 51, 59), river_depth: float = 5.0) -> None
```

Colorize a synthetic depth raster for use as a water overlay.

Use shallow and deep colors to establish a consistent water palette, then
adjust the depth transition and transparency to keep lake interiors from
looking unnaturally dark. The ``gamma`` curve controls how quickly water
moves toward the deep color. Shoreline feathering can soften hard raster
edges, while optional river styling improves the visibility of narrow rivers.

The result is an RGBA GeoTIFF suitable for compositing over the terrain map.
All depths at or beyond ``deep-at`` receive the deep color and opacity.

<details class="configuration" open markdown="1">
<summary>Configuration</summary>

rgb-0m:
    Water color at zero depth, as ``#RRGGBB`` or ``R,G,B``.
    Choose a color that blends naturally with the surrounding map.
rgb-deep:
    Color reached at ``deep-at`` meters. A subtly darker shade often
    suggests depth without making lake interiors appear like dark holes.
deep-at:
    Depth in meters where the deep color and opacity are reached
    (default 30). Shallower thresholds make more of the lake appear deep.
gamma:
    Depth-to-color curve (default 2.8). Values above 1 keep more water
    near the shallow color; values below 1 darken more quickly.
alpha-0m:
    Water opacity at zero depth, from 0 (transparent) to 255 (opaque).
    Lower values reveal more underlying terrain near shore. Default 150.
alpha-deep:
    Opacity at ``deep-at`` meters, from 0 to 255 (default 255).
    Higher values make deep water more solid and less transparent.
edge-ramp-px:
    Width of inward shoreline opacity feathering, in output pixels
    (default 0, disabled). Larger values produce a softer shoreline.
river-width-px:
    Outward river widening, in pixels (default 0, disabled).
    Use a small positive value to keep narrow rivers visible.
river-alpha:
    River opacity, 0–255 (default 235). Applies only when river widening
    is enabled; higher values make the river overlay more prominent.
river-rgb:
    River color, as ``#RRGGBB`` or ``R,G,B``. Applies only when river
    widening is enabled; match or complement the lake palette.
river-depth:
    Exact synthetic depth used to recognize river pixels (default 5 m).
    Must match the lake-depth generator's ``river-depth`` setting.

</details>

<details class="technical" open markdown="1">
<summary>Technical</summary>

Computes normalized depth ``min(depth / deep_at, 1) ** gamma`` for
channel-by-channel RGB and alpha interpolation. Shoreline feathering
uses a distance transform with block halos. River identification uses
exact equality against the configured constant depth, not a separate
river mask; non-river water is protected from river widening.

</details>

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`input_path` | <code>[Path](#pathlib.Path)</code> | Synthetic depth GeoTIFF to render. | *required*
`output_path` | <code>[Path](#pathlib.Path)</code> | Destination RGBA GeoTIFF. | *required*
`rgb_0m` | <code>[tuple](#tuple)[[int](#int), [int](#int), [int](#int)]</code> | RGB color at zero depth. | *required*
`rgb_deep` | <code>[tuple](#tuple)[[int](#int), [int](#int), [int](#int)]</code> | RGB color at ``deep_at``. | *required*
`deep_at` | <code>[float](#float)</code> | Depth threshold for the deep color in meters. | *required*
`gamma` | <code>[float](#float)</code> | Positive interpolation exponent. | *required*
`alpha_0m` | <code>[int](#int)</code> | Opacity at zero depth. | <code>150</code>
`alpha_deep` | <code>[int](#int)</code> | Opacity at ``deep_at``. | <code>255</code>
`progress` | <code>[bool](#bool)</code> | Whether to display block progress. | <code>True</code>
`edge_ramp_px` | <code>[float](#float)</code> | Shoreline feather width in pixels. | <code>0.0</code>
`river_width_px` | <code>[float](#float)</code> | Outward river widening in pixels. | <code>0.0</code>
`river_alpha` | <code>[int](#int)</code> | River overlay opacity. | <code>235</code>
`river_rgb` | <code>[tuple](#tuple)[[int](#int), [int](#int), [int](#int)]</code> | River overlay color. | <code>(38, 51, 59)</code>
`river_depth` | <code>[float](#float)</code> | Exact depth used to identify river pixels. | <code>5.0</code>

**Returns:**

Name | Type | Description
---- | ---- | -----------
`None` | <code>None</code> | Writes an RGBA GeoTIFF.

**Raises:**

Type | Description
---- | -----------
<code>[ValueError](#ValueError)</code> | If inputs or configuration are invalid.
<code>[OSError](#OSError)</code> | If raster files cannot be accessed.

#### `GeoVectorTools.render_lake_depth.render_rivers`

```python
render_rivers(src: rasterio.io.DatasetReader, window: Window, rgba: np.ndarray, *, river_depth: float, width_px: float, river_alpha: int, river_rgb: tuple[int, int, int]) -> None
```

Make narrow river polygons more visible in the water overlay.

Optionally widen the river footprint and apply its own color and opacity,
without recoloring existing non-river lake water.

<details class="technical" open markdown="1">
<summary>Technical</summary>

Identifies rivers by exact constant synthetic depth and applies an
antialiased outward dilation using padded raster reads.

</details>

#### `GeoVectorTools.render_lake_depth.shoreline_edge_factor`

```python
shoreline_edge_factor(src: rasterio.io.DatasetReader, window: Window, ramp_px: float) -> np.ndarray
```

Soften water opacity gradually inward from the shoreline.

<details class="technical" open markdown="1">
<summary>Technical</summary>

Samples a halo around each processing window so distance-based
feathering stays seamless across block boundaries. Raster outer edges
are not treated as shorelines.

</details>

### `GeoVectorTools.river_rasterize`

Rasterize weighted river centerlines onto the exact grid of a reference raster.

Each river reach is assigned a geographic width by linearly scaling a numeric
weight field, buffered by half that width, and rasterized as a binary mask.

The output exactly matches the reference raster's CRS, transform, extent, width,
and height. River pixels are 1 by default. Unused pixels are explicitly written
as 0, and 0 is also the default NoData value.

Example:

    river_rasterize.py         data/shapefiles/hydroshed/uswest_rivers.gpkg         build/Sedona/interim/Sedona_EVT_classes.tif         build/Sedona/interim/Sedona_river_mask.tif         --min-weight 20         --min-width-m 10         --max-width-m 250         --exclude-mask data/shapefiles/hydroshed/dry_basins.gpkg

Default weight mapping:

    weight 0.05 -> --min-width-m
    weight 600  -> --max-width-m

Widths are in metres, not pixels. The reference raster must therefore use a
projected CRS with metre units, such as EPSG:3857.

One or more ``--exclude-mask`` vector files may be supplied. Their polygon
geometries are unioned and removed from buffered river geometry before
rasterization, so excluded areas remain background/NoData.

**Functions:**

Name | Description
---- | -----------
[`add_cli_arguments`](#GeoVectorTools.river_rasterize.add_cli_arguments) | Register operation-specific command-line arguments.
[`ensure_meter_crs`](#GeoVectorTools.river_rasterize.ensure_meter_crs) | Require a projected CRS whose horizontal units are metres.
[`execute_cli`](#GeoVectorTools.river_rasterize.execute_cli) | Execute the operation with parsed arguments and return its original status.
[`iter_windows`](#GeoVectorTools.river_rasterize.iter_windows) | Yield windows covering the complete output raster.
[`load_exclusion_geometry`](#GeoVectorTools.river_rasterize.load_exclusion_geometry) | Load, reproject, clip, and union all exclusion-mask polygons.
[`query_tree`](#GeoVectorTools.river_rasterize.query_tree) | Return query hits for either Shapely 1.x or 2.x STRtree behavior.
[`rasterize_rivers`](#GeoVectorTools.river_rasterize.rasterize_rivers) | Create the exact-grid binary river mask.
[`read_and_buffer_rivers`](#GeoVectorTools.river_rasterize.read_and_buffer_rivers) | Read reaches near the target extent and return buffered river polygons.
[`scale_width`](#GeoVectorTools.river_rasterize.scale_width) | Map one river weight to a clamped geographic width in metres.
[`validate_args`](#GeoVectorTools.river_rasterize.validate_args) | Validate input paths and numeric parameters.

#### `GeoVectorTools.river_rasterize.add_cli_arguments`

```python
add_cli_arguments(parser: argparse.ArgumentParser) -> None
```

Register operation-specific command-line arguments.

#### `GeoVectorTools.river_rasterize.ensure_meter_crs`

```python
ensure_meter_crs(crs) -> None
```

Require a projected CRS whose horizontal units are metres.

#### `GeoVectorTools.river_rasterize.execute_cli`

```python
execute_cli(args: argparse.Namespace) -> int | None
```

Execute the operation with parsed arguments and return its original status.

#### `GeoVectorTools.river_rasterize.iter_windows`

```python
iter_windows(width: int, height: int, tile_size: int)
```

Yield windows covering the complete output raster.

#### `GeoVectorTools.river_rasterize.load_exclusion_geometry`

```python
load_exclusion_geometry(mask_paths: list[Path], *, target_crs, target_bounds)
```

Load, reproject, clip, and union all exclusion-mask polygons.

#### `GeoVectorTools.river_rasterize.query_tree`

```python
query_tree(tree: STRtree, geometries: list, query_geometry) -> list
```

Return query hits for either Shapely 1.x or 2.x STRtree behavior.

#### `GeoVectorTools.river_rasterize.rasterize_rivers`

```python
rasterize_rivers(args: argparse.Namespace) -> None
```

Create the exact-grid binary river mask.

#### `GeoVectorTools.river_rasterize.read_and_buffer_rivers`

```python
read_and_buffer_rivers(args: argparse.Namespace, *, target_crs, target_bounds, exclusion_geometry) -> list
```

Read reaches near the target extent and return buffered river polygons.

#### `GeoVectorTools.river_rasterize.scale_width`

```python
scale_width(weight: float, *, input_min: float, input_max: float, min_width_m: float, max_width_m: float) -> float
```

Map one river weight to a clamped geographic width in metres.

#### `GeoVectorTools.river_rasterize.validate_args`

```python
validate_args(args: argparse.Namespace) -> None
```

Validate input paths and numeric parameters.

### `GeoVectorTools.run_extract_osm`

Executable script for  Pure OSM feature extraction.

This script handles command-line argument parsing and orchestrates the osm extraction
process by configuring and running the ExtractOsm class. It reads an OSM file
and produces a base features CSV without any external data enrichment.

**Functions:**

Name | Description
---- | -----------
[`add_cli_arguments`](#GeoVectorTools.run_extract_osm.add_cli_arguments) | Register operation-specific command-line arguments.
[`execute_cli`](#GeoVectorTools.run_extract_osm.execute_cli) | Execute the operation with parsed arguments and return its original status.

#### `GeoVectorTools.run_extract_osm.add_cli_arguments`

```python
add_cli_arguments(parser: argparse.ArgumentParser) -> None
```

Register operation-specific command-line arguments.

#### `GeoVectorTools.run_extract_osm.execute_cli`

```python
execute_cli(args: argparse.Namespace) -> int | None
```

Execute the operation with parsed arguments and return its original status.

### `GeoVectorTools.significant_tag_counter`

Count significant OSM tag keys using explicit exclusion and grouping rules.

**Classes:**

Name | Description
---- | -----------
[`SignificantTagCounter`](#GeoVectorTools.significant_tag_counter.SignificantTagCounter) | Count keys: unlisted=1, exact 0=exclude, ``prefix*`` group=once.

#### `GeoVectorTools.significant_tag_counter.SignificantTagCounter`

```python
SignificantTagCounter(yaml_path: str, debug_nodes = None, log_level = None)
```

Count keys: unlisted=1, exact 0=exclude, ``prefix*`` group=once.

``count`` accepts string keys, mappings, or legacy OSM tag objects with ``.k``.
Values are never inspected. Legacy optional constructor/count arguments remain
accepted by existing GeoVectorTools call sites.

### `GeoVectorTools.spatial_matcher`

Generic point-to-point matching utilities.

**Modules:**

Name | Description
---- | -----------
[`candidates`](#GeoVectorTools.spatial_matcher.candidates) | PostGIS candidate generation, plausibility gating, and scoring.
[`config`](#GeoVectorTools.spatial_matcher.config) | YAML configuration loading and validation.
[`extents`](#GeoVectorTools.spatial_matcher.extents) | Named rectangular extents used by the spatial matching pipeline.
[`finalize`](#GeoVectorTools.spatial_matcher.finalize) | Final match selection with shared matches for coordinate-identical OSM entities.
[`models`](#GeoVectorTools.spatial_matcher.models) | Configuration models for the generic spatial matching pipeline.
[`orchestrator`](#GeoVectorTools.spatial_matcher.orchestrator) | Orchestration for generic external-to-OSM spatial matching.
[`outputs`](#GeoVectorTools.spatial_matcher.outputs) | CSV output and unmatched-attention reporting.
[`postgis`](#GeoVectorTools.spatial_matcher.postgis) | PostGIS staging-table and spatial-index construction.
[`reverse`](#GeoVectorTools.spatial_matcher.reverse) | Reverse OSM-to-external candidate selection.
[`sources`](#GeoVectorTools.spatial_matcher.sources) | Generic CSV loading, validation, and source normalization.
[`spatial`](#GeoVectorTools.spatial_matcher.spatial) | Spatial preparation helpers.
[`spatial_match`](#GeoVectorTools.spatial_matcher.spatial_match) | Command-line entry point for generic spatial matching.

**Classes:**

Name | Description
---- | -----------
[`CandidateConfig`](#GeoVectorTools.spatial_matcher.CandidateConfig) | Candidate generation, gating, and scoring configuration.
[`ColumnConversion`](#GeoVectorTools.spatial_matcher.ColumnConversion) | Define a numeric column conversion.
[`MatchingConfig`](#GeoVectorTools.spatial_matcher.MatchingConfig) | Configuration for matching two point datasets.
[`PlausibilityGates`](#GeoVectorTools.spatial_matcher.PlausibilityGates) | Hard gates applied to candidate pairs before ranking.
[`ScoreConfig`](#GeoVectorTools.spatial_matcher.ScoreConfig) | Weights used to rank plausible candidate pairs.
[`SourceSpec`](#GeoVectorTools.spatial_matcher.SourceSpec) | Describe how a CSV source maps into the matching system.

**Functions:**

Name | Description
---- | -----------
[`load_matching_config`](#GeoVectorTools.spatial_matcher.load_matching_config) | Load a spatial matching configuration from YAML.

#### `GeoVectorTools.spatial_matcher.CandidateConfig`

```python
CandidateConfig(max_radius_m: float, candidate_limit: int = 5, gates: PlausibilityGates = PlausibilityGates(), scoring: ScoreConfig = ScoreConfig()) -> None
```

Candidate generation, gating, and scoring configuration.

#### `GeoVectorTools.spatial_matcher.ColumnConversion`

```python
ColumnConversion(source: str, target: str, factor: float) -> None
```

Define a numeric column conversion.

#### `GeoVectorTools.spatial_matcher.MatchingConfig`

```python
MatchingConfig(osm: SourceSpec, external: SourceSpec, matching: CandidateConfig, output: OutputConfig = OutputConfig(), reporting: ReportingConfig = ReportingConfig()) -> None
```

Configuration for matching two point datasets.

#### `GeoVectorTools.spatial_matcher.PlausibilityGates`

```python
PlausibilityGates(max_match_field_delta: float | None = None) -> None
```

Hard gates applied to candidate pairs before ranking.

#### `GeoVectorTools.spatial_matcher.ScoreConfig`

```python
ScoreConfig(distance_weight: float = 1.0, match_field_weight: float = 5.0) -> None
```

Weights used to rank plausible candidate pairs.

The score is a penalty, so lower values are better::

    score = distance_m * distance_weight
          + match_field_delta * match_field_weight

The secondary-field term contributes only when a delta is available.

#### `GeoVectorTools.spatial_matcher.SourceSpec`

```python
SourceSpec(latitude: str, longitude: str, id_column: str | None = None, name_column: str | None = None, match_field: str | None = None, ignore_match_values: tuple[float, ...] = (), conversions: tuple[ColumnConversion, ...] = (), retain_fields: tuple[str, ...] = ()) -> None
```

Describe how a CSV source maps into the matching system.

#### `GeoVectorTools.spatial_matcher.load_matching_config`

```python
load_matching_config(path: str | Path) -> MatchingConfig
```

Load a spatial matching configuration from YAML.

#### `GeoVectorTools.spatial_matcher.candidates`

PostGIS candidate generation, plausibility gating, and scoring.

**Classes:**

Name | Description
---- | -----------
[`CandidateTable`](#GeoVectorTools.spatial_matcher.candidates.CandidateTable) | Metadata for a generated and scored candidate table.
[`PostGISCandidateBuilder`](#GeoVectorTools.spatial_matcher.candidates.PostGISCandidateBuilder) | Generate forward candidates, apply gates, and score plausible pairs.

##### `GeoVectorTools.spatial_matcher.candidates.CandidateTable`

```python
CandidateTable(schema: str, table: str, rows: int, plausible_rows: int, rejected_rows: int, scored_rows: int) -> None
```

Metadata for a generated and scored candidate table.

##### `GeoVectorTools.spatial_matcher.candidates.PostGISCandidateBuilder`

```python
PostGISCandidateBuilder(connection: Any, *, candidate_table: str = DEFAULT_CANDIDATE_TABLE) -> None
```

Generate forward candidates, apply gates, and score plausible pairs.

**Functions:**

Name | Description
---- | -----------
[`build`](#GeoVectorTools.spatial_matcher.candidates.PostGISCandidateBuilder.build) | Generate, gate, and score external-to-OSM candidate pairs.

###### `GeoVectorTools.spatial_matcher.candidates.PostGISCandidateBuilder.build`

```python
build(*, tables: SpatialIndexTables, config: MatchingConfig) -> CandidateTable
```

Generate, gate, and score external-to-OSM candidate pairs.

#### `GeoVectorTools.spatial_matcher.config`

YAML configuration loading and validation.

**Functions:**

Name | Description
---- | -----------
[`load_matching_config`](#GeoVectorTools.spatial_matcher.config.load_matching_config) | Load a spatial matching configuration from YAML.

##### `GeoVectorTools.spatial_matcher.config.load_matching_config`

```python
load_matching_config(path: str | Path) -> MatchingConfig
```

Load a spatial matching configuration from YAML.

#### `GeoVectorTools.spatial_matcher.extents`

Named rectangular extents used by the spatial matching pipeline.

**Classes:**

Name | Description
---- | -----------
[`Extent`](#GeoVectorTools.spatial_matcher.extents.Extent) | Rectangular processing extent.

**Functions:**

Name | Description
---- | -----------
[`get_extent`](#GeoVectorTools.spatial_matcher.extents.get_extent) | Return a configured extent by name.

##### `GeoVectorTools.spatial_matcher.extents.Extent`

```python
Extent(name: str, min_x: float, min_y: float, max_x: float, max_y: float, epsg: int = WEB_MERCATOR_EPSG) -> None
```

Rectangular processing extent.

##### `GeoVectorTools.spatial_matcher.extents.get_extent`

```python
get_extent(name: str) -> Extent
```

Return a configured extent by name.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`name` | <code>[str](#str)</code> | Case-insensitive extent name. | *required*

**Raises:**

Type | Description
---- | -----------
<code>[ValueError](#ValueError)</code> | If the extent is not configured.

#### `GeoVectorTools.spatial_matcher.finalize`

Final match selection with shared matches for coordinate-identical OSM entities.

**Classes:**

Name | Description
---- | -----------
[`FinalMatchTable`](#GeoVectorTools.spatial_matcher.finalize.FinalMatchTable) | Metadata for final matches, including shared-coordinate assignments.
[`PostGISFinalMatchBuilder`](#GeoVectorTools.spatial_matcher.finalize.PostGISFinalMatchBuilder) | Select one-to-one winners, then share matches at identical OSM coordinates.

##### `GeoVectorTools.spatial_matcher.finalize.FinalMatchTable`

```python
FinalMatchTable(schema: str, forward_best_table: str, final_table: str, forward_best_rows: int, mutual_best_rows: int, final_rows: int, shared_coordinate_rows: int = 0) -> None
```

Metadata for final matches, including shared-coordinate assignments.

##### `GeoVectorTools.spatial_matcher.finalize.PostGISFinalMatchBuilder`

```python
PostGISFinalMatchBuilder(connection: Any, *, candidate_table: str = DEFAULT_CANDIDATE_TABLE, reverse_best_table: str = DEFAULT_REVERSE_MATCH_TABLE, forward_best_table: str = DEFAULT_FORWARD_BEST_TABLE, final_table: str = DEFAULT_FINAL_TABLE) -> None
```

Select one-to-one winners, then share matches at identical OSM coordinates.

**Functions:**

Name | Description
---- | -----------
[`build`](#GeoVectorTools.spatial_matcher.finalize.PostGISFinalMatchBuilder.build) | Build final matches from the forward and reverse candidate results.

###### `GeoVectorTools.spatial_matcher.finalize.PostGISFinalMatchBuilder.build`

```python
build(*, tables: SpatialIndexTables) -> FinalMatchTable
```

Build final matches from the forward and reverse candidate results.

Phase 9 selects the best and second-best plausible OSM candidate for each
external point and records whether the best pair is also the reverse-best
pair.

Phase 10 conservatively enforces one-to-one assignment by allowing only
the strongest forward winner for each OSM point. Mutual-best status is
retained as diagnostic evidence but is not a hard requirement.

Phase 11 expands final matches to otherwise-unmatched OSM rows at
identical coordinates, provided reverse matching independently chose
the same external feature for those rows.

#### `GeoVectorTools.spatial_matcher.models`

Configuration models for the generic spatial matching pipeline.

**Classes:**

Name | Description
---- | -----------
[`AttentionConfig`](#GeoVectorTools.spatial_matcher.models.AttentionConfig) | Configuration for important unmatched external records.
[`CandidateConfig`](#GeoVectorTools.spatial_matcher.models.CandidateConfig) | Candidate generation, gating, and scoring configuration.
[`ColumnConversion`](#GeoVectorTools.spatial_matcher.models.ColumnConversion) | Define a numeric column conversion.
[`MatchingConfig`](#GeoVectorTools.spatial_matcher.models.MatchingConfig) | Configuration for matching two point datasets.
[`OutputConfig`](#GeoVectorTools.spatial_matcher.models.OutputConfig) | Configuration for the final match CSV.
[`OutputField`](#GeoVectorTools.spatial_matcher.models.OutputField) | Map one output CSV column to a staged source column.
[`PlausibilityGates`](#GeoVectorTools.spatial_matcher.models.PlausibilityGates) | Hard gates applied to candidate pairs before ranking.
[`ReportingConfig`](#GeoVectorTools.spatial_matcher.models.ReportingConfig) | Optional quality-control reporting configuration.
[`ScoreConfig`](#GeoVectorTools.spatial_matcher.models.ScoreConfig) | Weights used to rank plausible candidate pairs.
[`SourceSpec`](#GeoVectorTools.spatial_matcher.models.SourceSpec) | Describe how a CSV source maps into the matching system.

##### `GeoVectorTools.spatial_matcher.models.AttentionConfig`

```python
AttentionConfig(field: str, threshold: float) -> None
```

Configuration for important unmatched external records.

##### `GeoVectorTools.spatial_matcher.models.CandidateConfig`

```python
CandidateConfig(max_radius_m: float, candidate_limit: int = 5, gates: PlausibilityGates = PlausibilityGates(), scoring: ScoreConfig = ScoreConfig()) -> None
```

Candidate generation, gating, and scoring configuration.

##### `GeoVectorTools.spatial_matcher.models.ColumnConversion`

```python
ColumnConversion(source: str, target: str, factor: float) -> None
```

Define a numeric column conversion.

##### `GeoVectorTools.spatial_matcher.models.MatchingConfig`

```python
MatchingConfig(osm: SourceSpec, external: SourceSpec, matching: CandidateConfig, output: OutputConfig = OutputConfig(), reporting: ReportingConfig = ReportingConfig()) -> None
```

Configuration for matching two point datasets.

##### `GeoVectorTools.spatial_matcher.models.OutputConfig`

```python
OutputConfig(fields: tuple[tuple[str, OutputField], ...] = ()) -> None
```

Configuration for the final match CSV.

##### `GeoVectorTools.spatial_matcher.models.OutputField`

```python
OutputField(source: str, column: str) -> None
```

Map one output CSV column to a staged source column.

##### `GeoVectorTools.spatial_matcher.models.PlausibilityGates`

```python
PlausibilityGates(max_match_field_delta: float | None = None) -> None
```

Hard gates applied to candidate pairs before ranking.

##### `GeoVectorTools.spatial_matcher.models.ReportingConfig`

```python
ReportingConfig(attention: AttentionConfig | None = None) -> None
```

Optional quality-control reporting configuration.

##### `GeoVectorTools.spatial_matcher.models.ScoreConfig`

```python
ScoreConfig(distance_weight: float = 1.0, match_field_weight: float = 5.0) -> None
```

Weights used to rank plausible candidate pairs.

The score is a penalty, so lower values are better::

    score = distance_m * distance_weight
          + match_field_delta * match_field_weight

The secondary-field term contributes only when a delta is available.

##### `GeoVectorTools.spatial_matcher.models.SourceSpec`

```python
SourceSpec(latitude: str, longitude: str, id_column: str | None = None, name_column: str | None = None, match_field: str | None = None, ignore_match_values: tuple[float, ...] = (), conversions: tuple[ColumnConversion, ...] = (), retain_fields: tuple[str, ...] = ()) -> None
```

Describe how a CSV source maps into the matching system.

#### `GeoVectorTools.spatial_matcher.orchestrator`

Orchestration for generic external-to-OSM spatial matching.

**Classes:**

Name | Description
---- | -----------
[`PreparedSources`](#GeoVectorTools.spatial_matcher.orchestrator.PreparedSources) | Prepared sources and results from the complete matching pipeline.
[`SpatialMatchOrchestrator`](#GeoVectorTools.spatial_matcher.orchestrator.SpatialMatchOrchestrator) | Run the complete generic point-matching pipeline.

##### `GeoVectorTools.spatial_matcher.orchestrator.PreparedSources`

```python
PreparedSources(extent: Extent, config: MatchingConfig, osm: pd.DataFrame, external: pd.DataFrame, osm_input_rows: int, external_input_rows: int, spatial_indexes: SpatialIndexTables | None = None, candidates: CandidateTable | None = None, reverse_matches: ReverseMatchTable | None = None, final_matches: FinalMatchTable | None = None, output_files: OutputFiles | None = None) -> None
```

Prepared sources and results from the complete matching pipeline.

##### `GeoVectorTools.spatial_matcher.orchestrator.SpatialMatchOrchestrator`

Run the complete generic point-matching pipeline.

**Functions:**

Name | Description
---- | -----------
[`run`](#GeoVectorTools.spatial_matcher.orchestrator.SpatialMatchOrchestrator.run) | Run source preparation, matching, final selection, and output.

###### `GeoVectorTools.spatial_matcher.orchestrator.SpatialMatchOrchestrator.run`

```python
run(features_name: str | Path, external_name: str | Path, extent_name: str, config_name: str | Path, *, connection: Any | None = None, match_output: str | Path | None = None, external_output: str | Path | None = None) -> PreparedSources
```

Run source preparation, matching, final selection, and output.

Processing order:

1. Load and validate source coordinates.
2. Assign a stable ``external_id`` before filtering.
3. Project and filter both sources to the requested extent.
4. Apply configured numeric conversions.
5. Build PostGIS staging tables and spatial indexes.
6. Generate forward candidates and apply plausibility gates.
7. Score plausible forward candidates.
8. Run the same process in reverse and retain reverse-best candidates.
9. Select forward best/second-best candidates and mark mutual-best pairs.
10. Enforce one-to-one assignment.
11. Expand matches to eligible coordinate-identical features.
12. Write final match CSV and the filtered external CSV.
13. Optionally write high-attention unmatched diagnostics.

#### `GeoVectorTools.spatial_matcher.outputs`

CSV output and unmatched-attention reporting.

**Classes:**

Name | Description
---- | -----------
[`MatchOutputWriter`](#GeoVectorTools.spatial_matcher.outputs.MatchOutputWriter) | Write final generic match output and QC files.
[`OutputFiles`](#GeoVectorTools.spatial_matcher.outputs.OutputFiles) | Files written by the final output stage.

**Functions:**

Name | Description
---- | -----------
[`default_output_paths`](#GeoVectorTools.spatial_matcher.outputs.default_output_paths) | Derive default match and prepared-external output paths.

##### `GeoVectorTools.spatial_matcher.outputs.MatchOutputWriter`

```python
MatchOutputWriter(connection: Any) -> None
```

Write final generic match output and QC files.

**Functions:**

Name | Description
---- | -----------
[`write`](#GeoVectorTools.spatial_matcher.outputs.MatchOutputWriter.write) | Write final matches and the manageable filtered external dataset.

###### `GeoVectorTools.spatial_matcher.outputs.MatchOutputWriter.write`

```python
write(*, tables: SpatialIndexTables, config: MatchingConfig, external_frame: pd.DataFrame, match_output: str | Path, external_output: str | Path, final_table: str = DEFAULT_FINAL_TABLE, candidate_table: str = DEFAULT_CANDIDATE_TABLE) -> OutputFiles
```

Write final matches and the manageable filtered external dataset.

##### `GeoVectorTools.spatial_matcher.outputs.OutputFiles`

```python
OutputFiles(matches: Path, external: Path, attention_unmatched: Path | None = None, attention_unmatched_rows: int = 0) -> None
```

Files written by the final output stage.

##### `GeoVectorTools.spatial_matcher.outputs.default_output_paths`

```python
default_output_paths(*, features_name: str | Path, external_name: str | Path, extent_name: str) -> tuple[Path, Path]
```

Derive default match and prepared-external output paths.

#### `GeoVectorTools.spatial_matcher.postgis`

PostGIS staging-table and spatial-index construction.

**Classes:**

Name | Description
---- | -----------
[`PostGISSpatialIndexBuilder`](#GeoVectorTools.spatial_matcher.postgis.PostGISSpatialIndexBuilder) | Load prepared points into disposable PostGIS staging tables.
[`SpatialIndexTables`](#GeoVectorTools.spatial_matcher.postgis.SpatialIndexTables) | PostGIS staging tables created for spatial matching.

##### `GeoVectorTools.spatial_matcher.postgis.PostGISSpatialIndexBuilder`

```python
PostGISSpatialIndexBuilder(connection: Any, *, schema: str = DEFAULT_SCHEMA, osm_table: str = DEFAULT_OSM_TABLE, external_table: str = DEFAULT_EXTERNAL_TABLE) -> None
```

Load prepared points into disposable PostGIS staging tables.

The builder accepts an open PostgreSQL DB-API connection rather than owning
connection configuration. It supports psycopg 3 ``cursor.copy()`` and
psycopg2 ``cursor.copy_expert()`` bulk loading.

**Functions:**

Name | Description
---- | -----------
[`build`](#GeoVectorTools.spatial_matcher.postgis.PostGISSpatialIndexBuilder.build) | Create staging tables and GiST spatial indexes for both sources.

###### `GeoVectorTools.spatial_matcher.postgis.PostGISSpatialIndexBuilder.build`

```python
build(*, osm: pd.DataFrame, external: pd.DataFrame, epsg: int) -> SpatialIndexTables
```

Create staging tables and GiST spatial indexes for both sources.

Existing staging tables with the configured names are replaced. The
source data must already contain projected ``match_x`` and ``match_y``
columns in ``epsg``.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`osm` | <code>[DataFrame](#pandas.DataFrame)</code> | Prepared OSM dataframe. | *required*
`external` | <code>[DataFrame](#pandas.DataFrame)</code> | Prepared external dataframe. | *required*
`epsg` | <code>[int](#int)</code> | EPSG code represented by ``match_x`` and ``match_y``. | *required*

**Returns:**

Type | Description
---- | -----------
<code>[SpatialIndexTables](#GeoVectorTools.spatial_matcher.postgis.SpatialIndexTables)</code> | Metadata describing the created staging tables.

##### `GeoVectorTools.spatial_matcher.postgis.SpatialIndexTables`

```python
SpatialIndexTables(schema: str, osm_table: str, external_table: str, osm_rows: int, external_rows: int) -> None
```

PostGIS staging tables created for spatial matching.

**Attributes:**

Name | Type | Description
---- | ---- | -----------
[`schema`](#GeoVectorTools.spatial_matcher.postgis.SpatialIndexTables.schema) | <code>[str](#str)</code> | PostgreSQL schema containing both staging tables.
[`osm_table`](#GeoVectorTools.spatial_matcher.postgis.SpatialIndexTables.osm_table) | <code>[str](#str)</code> | OSM staging table name.
[`external_table`](#GeoVectorTools.spatial_matcher.postgis.SpatialIndexTables.external_table) | <code>[str](#str)</code> | External-source staging table name.
[`osm_rows`](#GeoVectorTools.spatial_matcher.postgis.SpatialIndexTables.osm_rows) | <code>[int](#int)</code> | Number of OSM rows loaded.
[`external_rows`](#GeoVectorTools.spatial_matcher.postgis.SpatialIndexTables.external_rows) | <code>[int](#int)</code> | Number of external rows loaded.

#### `GeoVectorTools.spatial_matcher.reverse`

Reverse OSM-to-external candidate selection.

**Classes:**

Name | Description
---- | -----------
[`PostGISReverseMatchBuilder`](#GeoVectorTools.spatial_matcher.reverse.PostGISReverseMatchBuilder) | Run candidate selection in reverse and retain each OSM point's best pair.
[`ReverseMatchTable`](#GeoVectorTools.spatial_matcher.reverse.ReverseMatchTable) | Metadata for reverse OSM-to-external matching.

##### `GeoVectorTools.spatial_matcher.reverse.PostGISReverseMatchBuilder`

```python
PostGISReverseMatchBuilder(connection: Any, *, candidate_table: str = DEFAULT_REVERSE_CANDIDATE_TABLE, best_table: str = DEFAULT_REVERSE_MATCH_TABLE) -> None
```

Run candidate selection in reverse and retain each OSM point's best pair.

**Functions:**

Name | Description
---- | -----------
[`build`](#GeoVectorTools.spatial_matcher.reverse.PostGISReverseMatchBuilder.build) | Generate reverse candidates, gate/score them, and choose one per OSM.

###### `GeoVectorTools.spatial_matcher.reverse.PostGISReverseMatchBuilder.build`

```python
build(*, tables: SpatialIndexTables, config: MatchingConfig) -> ReverseMatchTable
```

Generate reverse candidates, gate/score them, and choose one per OSM.

##### `GeoVectorTools.spatial_matcher.reverse.ReverseMatchTable`

```python
ReverseMatchTable(schema: str, candidate_table: str, best_table: str, candidate_rows: int, plausible_rows: int, matched_osm_rows: int) -> None
```

Metadata for reverse OSM-to-external matching.

#### `GeoVectorTools.spatial_matcher.sources`

Generic CSV loading, validation, and source normalization.

**Functions:**

Name | Description
---- | -----------
[`ensure_external_id`](#GeoVectorTools.spatial_matcher.sources.ensure_external_id) | Guarantee a stable external identifier before filtering.
[`load_source`](#GeoVectorTools.spatial_matcher.sources.load_source) | Load a configured point source and normalize its coordinates.
[`normalize_source`](#GeoVectorTools.spatial_matcher.sources.normalize_source) | Apply configured numeric normalization to a filtered source.

##### `GeoVectorTools.spatial_matcher.sources.ensure_external_id`

```python
ensure_external_id(frame: pd.DataFrame, spec: SourceSpec) -> pd.DataFrame
```

Guarantee a stable external identifier before filtering.

If the external source declares an ID column, its values are copied to the
canonical ``external_id`` column. Otherwise a one-based ID is generated from
the original CSV row order. Because this happens before extent filtering, the
generated ID remains traceable to the original source file.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`frame` | <code>[DataFrame](#pandas.DataFrame)</code> | Loaded external dataframe. | *required*
`spec` | <code>[SourceSpec](#GeoVectorTools.spatial_matcher.models.SourceSpec)</code> | External source configuration. | *required*

**Returns:**

Type | Description
---- | -----------
<code>[DataFrame](#pandas.DataFrame)</code> | Copy containing ``external_id``.

##### `GeoVectorTools.spatial_matcher.sources.load_source`

```python
load_source(path: str | Path, spec: SourceSpec, source_label: str) -> pd.DataFrame
```

Load a configured point source and normalize its coordinates.

Numeric conversions are intentionally deferred until after geographic
filtering. This avoids normalizing fields for rows that will never enter the
matching set, which is important for very large external datasets.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`path` | <code>[str](#str) \| [Path](#pathlib.Path)</code> | CSV file path. | *required*
`spec` | <code>[SourceSpec](#GeoVectorTools.spatial_matcher.models.SourceSpec)</code> | Column-role and conversion configuration. | *required*
`source_label` | <code>[str](#str)</code> | Name used in validation errors. | *required*

**Returns:**

Type | Description
---- | -----------
<code>[DataFrame](#pandas.DataFrame)</code> | Dataframe with validated numeric latitude and longitude columns.

**Raises:**

Type | Description
---- | -----------
<code>[ValueError](#ValueError)</code> | If required columns or coordinates are invalid.

##### `GeoVectorTools.spatial_matcher.sources.normalize_source`

```python
normalize_source(frame: pd.DataFrame, spec: SourceSpec, source_label: str) -> pd.DataFrame
```

Apply configured numeric normalization to a filtered source.

Each configured conversion creates a target column using::

    target = source * factor

A configured numeric match field is also normalized to numeric values after
conversions have been applied. This allows the match field to refer either
to an original source column or to a conversion target.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`frame` | <code>[DataFrame](#pandas.DataFrame)</code> | Extent-filtered source dataframe. | *required*
`spec` | <code>[SourceSpec](#GeoVectorTools.spatial_matcher.models.SourceSpec)</code> | Source configuration. | *required*
`source_label` | <code>[str](#str)</code> | Name used in validation errors. | *required*

**Returns:**

Type | Description
---- | -----------
<code>[DataFrame](#pandas.DataFrame)</code> | Copy with conversions and numeric match-field normalization applied.

#### `GeoVectorTools.spatial_matcher.spatial`

Spatial preparation helpers.

**Functions:**

Name | Description
---- | -----------
[`filter_points_to_extent`](#GeoVectorTools.spatial_matcher.spatial.filter_points_to_extent) | Filter WGS84 points to a rectangular projected extent.

##### `GeoVectorTools.spatial_matcher.spatial.filter_points_to_extent`

```python
filter_points_to_extent(frame: pd.DataFrame, *, longitude: str, latitude: str, extent: Extent) -> pd.DataFrame
```

Filter WGS84 points to a rectangular projected extent.

The projected coordinates are retained in ``match_x`` and ``match_y`` for
later database loading and candidate matching.

#### `GeoVectorTools.spatial_matcher.spatial_match`

Command-line entry point for generic spatial matching.
Given two lists of points, match the external points to feature points using a spatial join
and optional numeric field comparison.

**Functions:**

Name | Description
---- | -----------
[`add_cli_arguments`](#GeoVectorTools.spatial_matcher.spatial_match.add_cli_arguments) | Register operation-specific command-line arguments.
[`execute_cli`](#GeoVectorTools.spatial_matcher.spatial_match.execute_cli) | Execute the operation with parsed arguments and return its original status.
[`load_db_connection_config`](#GeoVectorTools.spatial_matcher.spatial_match.load_db_connection_config) | Load psycopg connection parameters from a database YAML file.

##### `GeoVectorTools.spatial_matcher.spatial_match.add_cli_arguments`

```python
add_cli_arguments(parser: argparse.ArgumentParser) -> None
```

Register operation-specific command-line arguments.

##### `GeoVectorTools.spatial_matcher.spatial_match.execute_cli`

```python
execute_cli(args: argparse.Namespace) -> int | None
```

Execute the operation with parsed arguments and return its original status.

##### `GeoVectorTools.spatial_matcher.spatial_match.load_db_connection_config`

```python
load_db_connection_config(path: str | Path) -> dict[str, Any]
```

Load psycopg connection parameters from a database YAML file.

### `GeoVectorTools.stats_db`

**Functions:**

Name | Description
---- | -----------
[`initialize_stats_db`](#GeoVectorTools.stats_db.initialize_stats_db) | Create the shared pipeline statistics schema if needed.
[`write_step_stats`](#GeoVectorTools.stats_db.write_step_stats) | Persist aggregate statistics for one pipeline step.

#### `GeoVectorTools.stats_db.initialize_stats_db`

```python
initialize_stats_db(db_path: Path) -> None
```

Create the shared pipeline statistics schema if needed.

#### `GeoVectorTools.stats_db.write_step_stats`

```python
write_step_stats(db_path: Path, run_id: str, step: str, metrics: Mapping[str, object]) -> None
```

Persist aggregate statistics for one pipeline step.

Numeric values are stored in ``value_numeric``; all other values are stored
in ``value_text``. Existing metrics for the same run/step are replaced so a
restarted step can safely publish its final statistics again.

### `GeoVectorTools.style_convertor`

Convert a development MapLibre style to use statically hosted resources.

Read a MapLibre GL style JSON file configured for local development with
Martin Tile Server and Maputnik, and write a derived style JSON file for
production deployment using static PMTiles and other hosted resources.

The conversion updates supported resource URLs:

* Vector sources: Replace HTTP tile endpoints with ``pmtiles://`` URLs.
* Raster sources: Replace HTTP tile endpoints with derived PMTiles URLs.
* Glyphs: Replace the root ``glyphs`` URL with the configured static font URL.
* Sprites: Replace the root ``sprite`` URL with the configured static sprite
  URL, convert local development URLs to relative paths, or preserve
  non-local external URLs.

Only explicitly supported source patterns are converted. Unsupported source
types and ambiguous URLs produce descriptive errors.

The input style is not modified.

**Classes:**

Name | Description
---- | -----------
[`ArgumentParserFactory`](#GeoVectorTools.style_convertor.ArgumentParserFactory) | Create the command-line argument parser.
[`AtomicStyleWriter`](#GeoVectorTools.style_convertor.AtomicStyleWriter) | Write converted style JSON without leaving partial output files.
[`CliWrapper`](#GeoVectorTools.style_convertor.CliWrapper) | CLI wrapper that parses config and runs the conversion workflow.
[`ConfigLoader`](#GeoVectorTools.style_convertor.ConfigLoader) | Load and validate conversion parameters from YAML.
[`ConversionParameterValidator`](#GeoVectorTools.style_convertor.ConversionParameterValidator) | Validate conversion settings before reading or writing output.
[`ConversionParameters`](#GeoVectorTools.style_convertor.ConversionParameters) | User-supplied conversion settings.
[`ConversionPaths`](#GeoVectorTools.style_convertor.ConversionPaths) | Resolved style input and output paths.
[`OutputPathBuilder`](#GeoVectorTools.style_convertor.OutputPathBuilder) | Build and validate the derived output style path.
[`StyleConversionError`](#GeoVectorTools.style_convertor.StyleConversionError) | Raised when style validation or conversion fails.
[`StyleConversionOrchestrator`](#GeoVectorTools.style_convertor.StyleConversionOrchestrator) | Coordinate validation, conversion, and output writing.
[`StyleConverter`](#GeoVectorTools.style_convertor.StyleConverter) | Convert validated style content to the static PMTiles format.
[`StyleJsonReader`](#GeoVectorTools.style_convertor.StyleJsonReader) | Read and parse a MapLibre style JSON file.
[`StyleStructureValidator`](#GeoVectorTools.style_convertor.StyleStructureValidator) | Validate that the input style can be converted safely.

**Functions:**

Name | Description
---- | -----------
[`build_orchestrator`](#GeoVectorTools.style_convertor.build_orchestrator) | Build the production conversion orchestrator.
[`main`](#GeoVectorTools.style_convertor.main) | Run the CLI entry point.

#### `GeoVectorTools.style_convertor.ArgumentParserFactory`

Create the command-line argument parser.

**Functions:**

Name | Description
---- | -----------
[`create`](#GeoVectorTools.style_convertor.ArgumentParserFactory.create) | Build the CLI parser.

##### `GeoVectorTools.style_convertor.ArgumentParserFactory.create`

```python
create() -> argparse.ArgumentParser
```

Build the CLI parser.

**Returns:**

Type | Description
---- | -----------
<code>[ArgumentParser](#argparse.ArgumentParser)</code> | Configured argument parser.

#### `GeoVectorTools.style_convertor.AtomicStyleWriter`

Write converted style JSON without leaving partial output files.

**Functions:**

Name | Description
---- | -----------
[`write`](#GeoVectorTools.style_convertor.AtomicStyleWriter.write) | Atomically write a style JSON file.

##### `GeoVectorTools.style_convertor.AtomicStyleWriter.write`

```python
write(style: dict[str, Any], output_file: Path) -> None
```

Atomically write a style JSON file.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`style` | <code>[dict](#dict)[[str](#str), [Any](#typing.Any)]</code> | Converted style object. | *required*
`output_file` | <code>[Path](#pathlib.Path)</code> | Destination path. | *required*

**Raises:**

Type | Description
---- | -----------
<code>[StyleConversionError](#GeoVectorTools.style_convertor.StyleConversionError)</code> | If the temporary write or replacement fails.

#### `GeoVectorTools.style_convertor.CliWrapper`

```python
CliWrapper(parser_factory: ArgumentParserFactory, config_loader: ConfigLoader, orchestrator: StyleConversionOrchestrator) -> None
```

CLI wrapper that parses config and runs the conversion workflow.

**Functions:**

Name | Description
---- | -----------
[`run`](#GeoVectorTools.style_convertor.CliWrapper.run) | Run the command-line program.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`parser_factory` | <code>[ArgumentParserFactory](#GeoVectorTools.style_convertor.ArgumentParserFactory)</code> | Builds the command-line parser. | *required*
`config_loader` | <code>[ConfigLoader](#GeoVectorTools.style_convertor.ConfigLoader)</code> | Loads conversion settings from YAML. | *required*
`orchestrator` | <code>[StyleConversionOrchestrator](#GeoVectorTools.style_convertor.StyleConversionOrchestrator)</code> | Runs the conversion workflow. | *required*

##### `GeoVectorTools.style_convertor.CliWrapper.run`

```python
run() -> int
```

Run the command-line program.

**Returns:**

Type | Description
---- | -----------
<code>[int](#int)</code> | Process exit code.

#### `GeoVectorTools.style_convertor.ConfigLoader`

Load and validate conversion parameters from YAML.

**Functions:**

Name | Description
---- | -----------
[`load`](#GeoVectorTools.style_convertor.ConfigLoader.load) | Read a config file and return conversion parameters.

##### `GeoVectorTools.style_convertor.ConfigLoader.load`

```python
load(config_path: Path) -> ConversionParameters
```

Read a config file and return conversion parameters.

Relative input paths are resolved relative to the YAML config file, not
the caller's current working directory. This makes GUI and CLI behavior
predictable.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`config_path` | <code>[Path](#pathlib.Path)</code> | YAML configuration file. | *required*

**Returns:**

Type | Description
---- | -----------
<code>[ConversionParameters](#GeoVectorTools.style_convertor.ConversionParameters)</code> | Conversion parameters.

**Raises:**

Type | Description
---- | -----------
<code>[StyleConversionError](#GeoVectorTools.style_convertor.StyleConversionError)</code> | If the file cannot be read or the ``convert_style`` section is invalid.

#### `GeoVectorTools.style_convertor.ConversionParameterValidator`

Validate conversion settings before reading or writing output.

**Functions:**

Name | Description
---- | -----------
[`validate`](#GeoVectorTools.style_convertor.ConversionParameterValidator.validate) | Validate parameters and derived output path.

##### `GeoVectorTools.style_convertor.ConversionParameterValidator.validate`

```python
validate(parameters: ConversionParameters, paths: ConversionPaths) -> None
```

Validate parameters and derived output path.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`parameters` | <code>[ConversionParameters](#GeoVectorTools.style_convertor.ConversionParameters)</code> | User-supplied conversion settings. | *required*
`paths` | <code>[ConversionPaths](#GeoVectorTools.style_convertor.ConversionPaths)</code> | Derived input/output paths. | *required*

**Raises:**

Type | Description
---- | -----------
<code>[StyleConversionError](#GeoVectorTools.style_convertor.StyleConversionError)</code> | If a setting is missing, unsafe, or ambiguous.

#### `GeoVectorTools.style_convertor.ConversionParameters`

```python
ConversionParameters(input_file: Path, vector_source_map: dict[str, str], output_suffix: str, overwrite: bool, glyphs_url: str, sprite_base_url: str | None) -> None
```

User-supplied conversion settings.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`input_file` | <code>[Path](#pathlib.Path)</code> | Source local-development MapLibre style JSON file. | *required*
`vector_source_map` | <code>[dict](#dict)[[str](#str), [str](#str)]</code> | Mapping of style source names to PMTiles filenames. | *required*
`output_suffix` | <code>[str](#str)</code> | Suffix appended to the input stem to derive the output filename. For example, ``styles`` + ``_S`` becomes ``styles_S.json``. | *required*
`overwrite` | <code>[bool](#bool)</code> | Whether an existing output file may be replaced. | *required*
`glyphs_url` | <code>[str](#str)</code> | Static glyph/font URL pattern for the converted style. | *required*
`sprite_base_url` | <code>[str](#str) \| None</code> | Optional static sprite base URL. MapLibre expects this value without the ``.json`` or ``.png`` extension. | *required*

#### `GeoVectorTools.style_convertor.ConversionPaths`

```python
ConversionPaths(input_file: Path, output_file: Path) -> None
```

Resolved style input and output paths.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`input_file` | <code>[Path](#pathlib.Path)</code> | Source style path. | *required*
`output_file` | <code>[Path](#pathlib.Path)</code> | Derived output style path. | *required*

#### `GeoVectorTools.style_convertor.OutputPathBuilder`

Build and validate the derived output style path.

**Functions:**

Name | Description
---- | -----------
[`build`](#GeoVectorTools.style_convertor.OutputPathBuilder.build) | Create the output path from the input path and suffix.

##### `GeoVectorTools.style_convertor.OutputPathBuilder.build`

```python
build(input_file: Path, output_suffix: str) -> Path
```

Create the output path from the input path and suffix.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`input_file` | <code>[Path](#pathlib.Path)</code> | Input style JSON path. | *required*
`output_suffix` | <code>[str](#str)</code> | Suffix to append to the input stem. | *required*

**Returns:**

Type | Description
---- | -----------
<code>[Path](#pathlib.Path)</code> | Output path in the same directory as ``input_file``.

**Raises:**

Type | Description
---- | -----------
<code>[StyleConversionError](#GeoVectorTools.style_convertor.StyleConversionError)</code> | If the input extension or output suffix is unsafe, or if the output would equal the input file.

#### `GeoVectorTools.style_convertor.StyleConversionError`

Bases: <code>[Exception](#Exception)</code>

Raised when style validation or conversion fails.

#### `GeoVectorTools.style_convertor.StyleConversionOrchestrator`

```python
StyleConversionOrchestrator(path_builder: OutputPathBuilder, parameter_validator: ConversionParameterValidator, reader: StyleJsonReader, structure_validator: StyleStructureValidator, converter: StyleConverter, writer: AtomicStyleWriter) -> None
```

Coordinate validation, conversion, and output writing.

**Functions:**

Name | Description
---- | -----------
[`run`](#GeoVectorTools.style_convertor.StyleConversionOrchestrator.run) | Run the full conversion workflow.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`path_builder` | <code>[OutputPathBuilder](#GeoVectorTools.style_convertor.OutputPathBuilder)</code> | Builds the derived output path. | *required*
`parameter_validator` | <code>[ConversionParameterValidator](#GeoVectorTools.style_convertor.ConversionParameterValidator)</code> | Validates user parameters. | *required*
`reader` | <code>[StyleJsonReader](#GeoVectorTools.style_convertor.StyleJsonReader)</code> | Reads the input style JSON. | *required*
`structure_validator` | <code>[StyleStructureValidator](#GeoVectorTools.style_convertor.StyleStructureValidator)</code> | Validates source style structure. | *required*
`converter` | <code>[StyleConverter](#GeoVectorTools.style_convertor.StyleConverter)</code> | Converts validated style content. | *required*
`writer` | <code>[AtomicStyleWriter](#GeoVectorTools.style_convertor.AtomicStyleWriter)</code> | Writes output atomically. | *required*

##### `GeoVectorTools.style_convertor.StyleConversionOrchestrator.run`

```python
run(parameters: ConversionParameters) -> Path
```

Run the full conversion workflow.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`parameters` | <code>[ConversionParameters](#GeoVectorTools.style_convertor.ConversionParameters)</code> | Conversion settings. | *required*

**Returns:**

Type | Description
---- | -----------
<code>[Path](#pathlib.Path)</code> | Path to the written output file.

**Raises:**

Type | Description
---- | -----------
<code>[StyleConversionError](#GeoVectorTools.style_convertor.StyleConversionError)</code> | If validation, conversion, or writing fails.

#### `GeoVectorTools.style_convertor.StyleConverter`

Convert validated style content to the static PMTiles format.

**Functions:**

Name | Description
---- | -----------
[`convert`](#GeoVectorTools.style_convertor.StyleConverter.convert) | Return a converted copy of a validated style.

##### `GeoVectorTools.style_convertor.StyleConverter.convert`

```python
convert(style: dict[str, Any], parameters: ConversionParameters) -> dict[str, Any]
```

Return a converted copy of a validated style.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`style` | <code>[dict](#dict)[[str](#str), [Any](#typing.Any)]</code> | Parsed and validated source style. | *required*
`parameters` | <code>[ConversionParameters](#GeoVectorTools.style_convertor.ConversionParameters)</code> | Conversion parameters. | *required*

**Returns:**

Type | Description
---- | -----------
<code>[dict](#dict)[[str](#str), [Any](#typing.Any)]</code> | Converted style dictionary.

**Raises:**

Type | Description
---- | -----------
<code>[StyleConversionError](#GeoVectorTools.style_convertor.StyleConversionError)</code> | If an unexpected unsupported source appears.

#### `GeoVectorTools.style_convertor.StyleJsonReader`

Read and parse a MapLibre style JSON file.

**Functions:**

Name | Description
---- | -----------
[`read`](#GeoVectorTools.style_convertor.StyleJsonReader.read) | Load a style JSON file.

##### `GeoVectorTools.style_convertor.StyleJsonReader.read`

```python
read(input_file: Path) -> dict[str, Any]
```

Load a style JSON file.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`input_file` | <code>[Path](#pathlib.Path)</code> | File to read. | *required*

**Returns:**

Type | Description
---- | -----------
<code>[dict](#dict)[[str](#str), [Any](#typing.Any)]</code> | Parsed style object.

**Raises:**

Type | Description
---- | -----------
<code>[StyleConversionError](#GeoVectorTools.style_convertor.StyleConversionError)</code> | If the file is missing, unreadable, invalid JSON, or does not contain a root object.

#### `GeoVectorTools.style_convertor.StyleStructureValidator`

Validate that the input style can be converted safely.

**Functions:**

Name | Description
---- | -----------
[`validate`](#GeoVectorTools.style_convertor.StyleStructureValidator.validate) | Validate supported root fields and sources.

##### `GeoVectorTools.style_convertor.StyleStructureValidator.validate`

```python
validate(style: dict[str, Any], vector_source_map: dict[str, str]) -> None
```

Validate supported root fields and sources.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`style` | <code>[dict](#dict)[[str](#str), [Any](#typing.Any)]</code> | Parsed MapLibre style object. | *required*
`vector_source_map` | <code>[dict](#dict)[[str](#str), [str](#str)]</code> | Mapping from source name to PMTiles filename. | *required*

**Raises:**

Type | Description
---- | -----------
<code>[StyleConversionError](#GeoVectorTools.style_convertor.StyleConversionError)</code> | If the style contains unsupported or ambiguous source definitions.

#### `GeoVectorTools.style_convertor.build_orchestrator`

```python
build_orchestrator() -> StyleConversionOrchestrator
```

Build the production conversion orchestrator.

**Returns:**

Type | Description
---- | -----------
<code>[StyleConversionOrchestrator](#GeoVectorTools.style_convertor.StyleConversionOrchestrator)</code> | Fully wired style-conversion orchestrator.

#### `GeoVectorTools.style_convertor.main`

```python
main() -> int
```

Run the CLI entry point.

**Returns:**

Type | Description
---- | -----------
<code>[int](#int)</code> | Process exit code.

### `GeoVectorTools.text_similarity`

Normalize and compare real-world entity names.

The module separates text matching into two stages:

1. :func:`prepare_text` performs normalization once before candidate matching.
2. :func:`text_similarity` compares two prepared values and returns both the
   component scores and their conservative harmonic-mean score.

This is useful for  entity matching where  candidates may contain
minor spelling differences, reordered words, abbreviations, or extra terms.

**Classes:**

Name | Description
---- | -----------
[`CleaningRule`](#GeoVectorTools.text_similarity.CleaningRule) | Regex substitution applied during text preparation.
[`PreparedText`](#GeoVectorTools.text_similarity.PreparedText) | Precomputed text representations used by the similarity scorer.
[`TextPreprocessConfig`](#GeoVectorTools.text_similarity.TextPreprocessConfig) | Configuration for entity-name preprocessing.
[`TextSimilarityResult`](#GeoVectorTools.text_similarity.TextSimilarityResult) | Detailed fuzzy-text comparison result.

**Functions:**

Name | Description
---- | -----------
[`cleaning_rules_from_mappings`](#GeoVectorTools.text_similarity.cleaning_rules_from_mappings) | Convert configuration mappings into immutable cleaning rules.
[`harmonic_mean`](#GeoVectorTools.text_similarity.harmonic_mean) | Return the harmonic mean of two non-negative scores.
[`prepare_text`](#GeoVectorTools.text_similarity.prepare_text) | Prepare an entity name for repeated fuzzy matching.
[`text_similarity`](#GeoVectorTools.text_similarity.text_similarity) | Compare two prepared entity names.

#### `GeoVectorTools.text_similarity.CleaningRule`

```python
CleaningRule(pattern: str, replacement: str = '') -> None
```

Regex substitution applied during text preparation.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`pattern` | <code>[str](#str)</code> | Regular expression to replace. | *required*
`replacement` | <code>[str](#str)</code> | Replacement string. | <code>''</code>

#### `GeoVectorTools.text_similarity.PreparedText`

```python
PreparedText(normalized: str, cleaned: str) -> None
```

Precomputed text representations used by the similarity scorer.

#### `GeoVectorTools.text_similarity.TextPreprocessConfig`

```python
TextPreprocessConfig(unicode_form: str | None = DEFAULT_UNICODE_FORM, ascii_fold: bool = False, lowercase: bool = True, remove_punctuation: bool = True, cleaning_rules: tuple[CleaningRule, ...] = (), noise_words: tuple[str, ...] = ()) -> None
```

Configuration for entity-name preprocessing.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`unicode_form` | <code>[str](#str) \| None</code> | Unicode normalization form. Use ``None`` to disable Unicode normalization. | <code>[DEFAULT_UNICODE_FORM](#GeoVectorTools.text_similarity.DEFAULT_UNICODE_FORM)</code>
`ascii_fold` | <code>[bool](#bool)</code> | If true, remove accents and characters that cannot be represented as ASCII. This is useful for some Latin-script datasets but should normally remain false for multilingual data. | <code>False</code>
`lowercase` | <code>[bool](#bool)</code> | Convert text to lowercase. | <code>True</code>
`remove_punctuation` | <code>[bool](#bool)</code> | Remove ASCII punctuation. | <code>True</code>
`cleaning_rules` | <code>[tuple](#tuple)[[CleaningRule](#GeoVectorTools.text_similarity.CleaningRule), ...]</code> | Ordered regex substitutions applied before noise-word removal. | <code>()</code>
`noise_words` | <code>[tuple](#tuple)[[str](#str), ...]</code> | Words or phrases removed only from the aggressively cleaned representation. | <code>()</code>

#### `GeoVectorTools.text_similarity.TextSimilarityResult`

```python
TextSimilarityResult(score: float | None, token_sort_score: float | None, partial_score: float | None) -> None
```

Detailed fuzzy-text comparison result.

**Attributes:**

Name | Type | Description
---- | ---- | -----------
[`has_evidence`](#GeoVectorTools.text_similarity.TextSimilarityResult.has_evidence) | <code>[bool](#bool)</code> | Return whether the comparison produced usable text evidence.

##### `GeoVectorTools.text_similarity.TextSimilarityResult.has_evidence`

```python
has_evidence: bool
```

Return whether the comparison produced usable text evidence.

#### `GeoVectorTools.text_similarity.cleaning_rules_from_mappings`

```python
cleaning_rules_from_mappings(rules: Iterable[Mapping[str, str]]) -> tuple[CleaningRule, ...]
```

Convert configuration mappings into immutable cleaning rules.

This helper is convenient when rules are loaded from YAML.

Each mapping must contain ``pattern`` and may contain either ``replacement``
or ``replace``.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`rules` | <code>[Iterable](#typing.Iterable)[[Mapping](#typing.Mapping)[[str](#str), [str](#str)]]</code> | Ordered configuration mappings. | *required*

**Returns:**

Type | Description
---- | -----------
<code>[tuple](#tuple)[[CleaningRule](#GeoVectorTools.text_similarity.CleaningRule), ...]</code> | Parsed cleaning rules.

**Raises:**

Type | Description
---- | -----------
<code>[ValueError](#ValueError)</code> | If a rule does not define a pattern.

#### `GeoVectorTools.text_similarity.harmonic_mean`

```python
harmonic_mean(first: float, second: float) -> float
```

Return the harmonic mean of two non-negative scores.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`first` | <code>[float](#float)</code> | First score. | *required*
`second` | <code>[float](#float)</code> | Second score. | *required*

**Returns:**

Type | Description
---- | -----------
<code>[float](#float)</code> | Harmonic mean, or ``0.0`` if either score is not positive.

#### `GeoVectorTools.text_similarity.prepare_text`

```python
prepare_text(text: object, config: TextPreprocessConfig | None = None) -> PreparedText
```

Prepare an entity name for repeated fuzzy matching.

Preparation should normally occur once when a source row is loaded.
Candidate comparisons can then
reuse the prepared representations.

The normalization pipeline is:

1. Unicode normalization, if configured.
2. Optional ASCII folding.
3. Lowercasing.
4. Ordered regex substitutions.
5. Optional punctuation removal.
6. Whitespace collapse.

The ``cleaned`` representation additionally removes configured noise words
after regex substitutions and before punctuation removal.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`text` | <code>[object](#object)</code> | Raw input value. Non-string values produce empty representations. | *required*
`config` | <code>[TextPreprocessConfig](#GeoVectorTools.text_similarity.TextPreprocessConfig) \| None</code> | Preprocessing options. Defaults to :class:`TextPreprocessConfig`. | <code>None</code>

**Returns:**

Type | Description
---- | -----------
<code>[PreparedText](#GeoVectorTools.text_similarity.PreparedText)</code> | Prepared normalized and aggressively cleaned representations.

#### `GeoVectorTools.text_similarity.text_similarity`

```python
text_similarity(first: PreparedText, second: PreparedText) -> TextSimilarityResult
```

Compare two prepared entity names.

``token_sort_ratio`` compares normalized full names while tolerating
word-order changes. ``partial_ratio`` compares aggressively cleaned names
and tolerates extra or missing terms. Their harmonic mean is intentionally
conservative: both comparisons must be reasonably strong for the final
score to remain high.

Empty or fully stripped names provide no text evidence and return ``None``
scores instead of treating missing values as a successful match.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`first` | <code>[PreparedText](#GeoVectorTools.text_similarity.PreparedText)</code> | First preprocessed entity name. | *required*
`second` | <code>[PreparedText](#GeoVectorTools.text_similarity.PreparedText)</code> | Second preprocessed entity name. | *required*

**Returns:**

Type | Description
---- | -----------
<code>[TextSimilarityResult](#GeoVectorTools.text_similarity.TextSimilarityResult)</code> | Component scores and the combined harmonic-mean score.

### `GeoVectorTools.util`

**Classes:**

Name | Description
---- | -----------
[`CommandArgumentParser`](#GeoVectorTools.util.CommandArgumentParser) | Report argument errors with an ERROR prefix and usage information.
[`ProgressReporter`](#GeoVectorTools.util.ProgressReporter) | Report actual progress with a time-weighted EMA of interval throughput.

**Functions:**

Name | Description
---- | -----------
[`format_duration`](#GeoVectorTools.util.format_duration) | Format a duration as seconds, minutes and seconds, or hours, minutes and seconds.

#### `GeoVectorTools.util.CommandArgumentParser`

Bases: <code>[ArgumentParser](#argparse.ArgumentParser)</code>

Report argument errors with an ERROR prefix and usage information.

#### `GeoVectorTools.util.ProgressReporter`

```python
ProgressReporter(label: str, total: int | None = None, interval: float = 1.0)
```

Report actual progress with a time-weighted EMA of interval throughput.

Rate samples use the count and time differences between reports. The
first sample covers the warmup period; later samples gradually replace
older observations. ETA uses the same smoothed rate as the display.

**Functions:**

Name | Description
---- | -----------
[`finish`](#GeoVectorTools.util.ProgressReporter.finish) | Emit the final progress report and actual elapsed duration.
[`update`](#GeoVectorTools.util.ProgressReporter.update) | Record progress and emit a report when due.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`label` | <code>[str](#str)</code> | Human-readable stage name. | *required*
`total` | <code>[int](#int) \| None</code> | Total feature count, or None if unknown. | <code>None</code>
`interval` | <code>[float](#float)</code> | Minimum seconds between progress reports. | <code>1.0</code>

##### `GeoVectorTools.util.ProgressReporter.finish`

```python
finish(detail: str = '') -> None
```

Emit the final progress report and actual elapsed duration.

##### `GeoVectorTools.util.ProgressReporter.update`

```python
update(current: int | None = None, detail: str = '', *, force: bool = False) -> None
```

Record progress and emit a report when due.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`current` | <code>[int](#int) \| None</code> | Cumulative processed count, or None to retain it. | <code>None</code>
`detail` | <code>[str](#str)</code> | Optional status detail. | <code>''</code>
`force` | <code>[bool](#bool)</code> | Bypass the reporting interval. | <code>False</code>

#### `GeoVectorTools.util.format_duration`

```python
format_duration(seconds: float) -> str
```

Format a duration as seconds, minutes and seconds, or hours, minutes and seconds.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`seconds` | <code>[float](#float)</code> | Duration in seconds, rounded to the nearest whole second. | *required*

**Returns:**

Type | Description
---- | -----------
<code>[str](#str)</code> | Compact, human-readable duration (e.g. 1h 12m 47s).

### `GeoVectorTools.validate_elevation`

Validate PostGIS OSM peak elevations against a DEM, with resumable batch commits.

The OSM peaks view reads tags -> 'ele', so corrections update that hstore key.
The first observed original is retained in planet_osm_point.osm_ele (if NULL).
Run after OSM import and before publication/extraction.

**Classes:**

Name | Description
---- | -----------
[`ElevationCache`](#GeoVectorTools.validate_elevation.ElevationCache) | Cache DEM observations by DEM version and exact WGS84 coordinates.

**Functions:**

Name | Description
---- | -----------
[`add_cli_arguments`](#GeoVectorTools.validate_elevation.add_cli_arguments) | Register operation-specific command-line arguments.
[`decide`](#GeoVectorTools.validate_elevation.decide) | Return (replacement or None, reason). A None replacement means no write.
[`execute_cli`](#GeoVectorTools.validate_elevation.execute_cli) | Execute the operation with parsed arguments and return its original status.
[`parse_elevation`](#GeoVectorTools.validate_elevation.parse_elevation) | Parse OSM elevations into meters, including values explicitly marked ft.

#### `GeoVectorTools.validate_elevation.ElevationCache`

```python
ElevationCache(cache_file: Path, dem_path: Path, dataset)
```

Cache DEM observations by DEM version and exact WGS84 coordinates.

DEM identity uses filename, byte size, and nanosecond modification time.
NULL sample values deliberately cache NoData observations.

**Functions:**

Name | Description
---- | -----------
[`lookup_batch`](#GeoVectorTools.validate_elevation.ElevationCache.lookup_batch) | Return index-to-elevation hits and index-to-location cache misses.
[`save_batch`](#GeoVectorTools.validate_elevation.ElevationCache.save_batch) | Persist (lat, lon, elevation) observations after a completed batch.

##### `GeoVectorTools.validate_elevation.ElevationCache.lookup_batch`

```python
lookup_batch(locations)
```

Return index-to-elevation hits and index-to-location cache misses.

Locations are (lat, lon), or None if outside coverage. All returned
hits include explicit NoData (None) observations.

##### `GeoVectorTools.validate_elevation.ElevationCache.save_batch`

```python
save_batch(samples)
```

Persist (lat, lon, elevation) observations after a completed batch.

#### `GeoVectorTools.validate_elevation.add_cli_arguments`

```python
add_cli_arguments(p: argparse.ArgumentParser) -> None
```

Register operation-specific command-line arguments.

#### `GeoVectorTools.validate_elevation.decide`

```python
decide(original, dem, threshold = 1000)
```

Return (replacement or None, reason). A None replacement means no write.

#### `GeoVectorTools.validate_elevation.execute_cli`

```python
execute_cli(args: argparse.Namespace) -> int | None
```

Execute the operation with parsed arguments and return its original status.

#### `GeoVectorTools.validate_elevation.parse_elevation`

```python
parse_elevation(raw)
```

Parse OSM elevations into meters, including values explicitly marked ft.

### `GeoVectorTools.vector_layer_config`

Strict, database-independent parser and semantic validator for VectorLayers v1.

Requires PyYAML. No database connections, SQL generation, or filesystem writes.

### `GeoVectorTools.wiki_cache_repository`

SQLite persistence for the existing schema-v2 Wikipedia/Wikidata cache.

No Wikimedia interpretation, lookup-key normalization or matching policy lives here.
The caller supplies existing cache keys and original entry mappings.  Database
opening never initializes or upgrades a cache.  JSON migration is a separate tool.

### `GeoVectorTools.wiki_categories`

Build and incrementally update a local Wikidata category cache.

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
documented domain state.

**Functions:**

Name | Description
---- | -----------
[`add_cli_arguments`](#GeoVectorTools.wiki_categories.add_cli_arguments) | Register operation-specific command-line arguments.
[`cached_qids`](#GeoVectorTools.wiki_categories.cached_qids) | Return validated QIDs already present in the category cache.
[`execute_cli`](#GeoVectorTools.wiki_categories.execute_cli) | Execute the operation with parsed arguments and return its original status.
[`extract_label`](#GeoVectorTools.wiki_categories.extract_label) | Extract a human-readable label from a Wikidata entity.
[`extract_subclass_qids`](#GeoVectorTools.wiki_categories.extract_subclass_qids) | Extract direct P279 item targets from a Wikidata entity.
[`load_category_cache`](#GeoVectorTools.wiki_categories.load_category_cache) | Load or initialize the local category cache.
[`load_json_mapping`](#GeoVectorTools.wiki_categories.load_json_mapping) | Load a JSON object from disk.
[`request_wikidata`](#GeoVectorTools.wiki_categories.request_wikidata) | Fetch Wikidata labels and direct P279 claims for one QID batch.
[`save_category_cache`](#GeoVectorTools.wiki_categories.save_category_cache) | Atomically save the category cache only when its contents changed.
[`update_category_cache`](#GeoVectorTools.wiki_categories.update_category_cache) | Recursively resolve all observed P31 classes and their P279 ancestors.
[`validate_qid`](#GeoVectorTools.wiki_categories.validate_qid) | Validate and return a Wikidata QID.
[`write_marker_file`](#GeoVectorTools.wiki_categories.write_marker_file) | Atomically create or refresh the profile-specific success marker.

#### `GeoVectorTools.wiki_categories.add_cli_arguments`

```python
add_cli_arguments(parser: argparse.ArgumentParser) -> None
```

Register operation-specific command-line arguments.

#### `GeoVectorTools.wiki_categories.cached_qids`

```python
cached_qids(category_cache: dict[str, Any]) -> set[str]
```

Return validated QIDs already present in the category cache.

#### `GeoVectorTools.wiki_categories.execute_cli`

```python
execute_cli(args: argparse.Namespace) -> int | None
```

Execute the operation with parsed arguments and return its original status.

#### `GeoVectorTools.wiki_categories.extract_label`

```python
extract_label(entity: dict[str, Any], qid: str, language: str) -> str | None
```

Extract a human-readable label from a Wikidata entity.

Prefer the requested language. ``wbgetentities`` is called with
``languagefallback=1``, so Wikidata may legitimately return a label in another
language when the requested one is unavailable. If the entity has no returned
label at all, preserve that as ``None``; labels are diagnostic metadata and
must not prevent construction of the P279 class graph.

#### `GeoVectorTools.wiki_categories.extract_subclass_qids`

```python
extract_subclass_qids(entity: dict[str, Any], qid: str) -> list[str]
```

Extract direct P279 item targets from a Wikidata entity.

#### `GeoVectorTools.wiki_categories.load_category_cache`

```python
load_category_cache(path: Path) -> dict[str, Any]
```

Load or initialize the local category cache.

#### `GeoVectorTools.wiki_categories.load_json_mapping`

```python
load_json_mapping(path: Path, *, missing_ok: bool = False) -> dict[str, Any]
```

Load a JSON object from disk.

#### `GeoVectorTools.wiki_categories.request_wikidata`

```python
request_wikidata(qids: list[str], *, language: str, headers: dict[str, str]) -> dict[str, Any]
```

Fetch Wikidata labels and direct P279 claims for one QID batch.

#### `GeoVectorTools.wiki_categories.save_category_cache`

```python
save_category_cache(cache: dict[str, Any], path: Path) -> bool
```

Atomically save the category cache only when its contents changed.

The cache is serialized deterministically to a temporary file. If that file
is byte-for-byte identical to the existing cache, the temporary file is
removed and the existing cache is left untouched so its modification time is
preserved.

**Returns:**

Type | Description
---- | -----------
<code>[bool](#bool)</code> | True when the cache file was created or replaced, otherwise False.

#### `GeoVectorTools.wiki_categories.update_category_cache`

```python
update_category_cache(*, instance_of_qids: set[str], category_cache: dict[str, Any], language: str, headers: dict[str, str]) -> tuple[dict[str, Any], int]
```

Recursively resolve all observed P31 classes and their P279 ancestors.

Existing cache entries are trusted and skipped. Newly discovered parent QIDs
are added to the pending set until no unresolved classes remain.

#### `GeoVectorTools.wiki_categories.validate_qid`

```python
validate_qid(value: object, *, context: str) -> str
```

Validate and return a Wikidata QID.

#### `GeoVectorTools.wiki_categories.write_marker_file`

```python
write_marker_file(path: Path) -> None
```

Atomically create or refresh the profile-specific success marker.

### `GeoVectorTools.wikipedia`

**Classes:**

Name | Description
---- | -----------
[`Wikipedia`](#GeoVectorTools.wikipedia.Wikipedia) | Own Wikipedia acquisition and the shared on-disk cache.

**Functions:**

Name | Description
---- | -----------
[`fetch_wikidata_entities_sqlite`](#GeoVectorTools.wikipedia.fetch_wikidata_entities_sqlite) | Existing Wikidata acquisition rules with indexed reads and incremental writes.

#### `GeoVectorTools.wikipedia.Wikipedia`

```python
Wikipedia(cache_file: Path, headers: Dict[str, str], *, dry_run: bool = False, fallback_search: bool = False, trace_titles: Set[str] | None = None) -> None
```

Own Wikipedia acquisition and the shared on-disk cache.

``lookup_many(keys)`` is the normal bulk acquisition interface. It accepts an
arbitrary iterable of cache keys, normalizes cache identity internally, checks
cached entries immediately, and batches uncached exact-title requests. Callers
never need to know either the cache-key representation or Wikimedia API batch
size.

``lookup(key)`` remains as a convenience operation for isolated lookups.
Redirected and resolved Wikipedia titles remain value metadata; they never
replace the normalized lookup identity.

SQLite records are read individually. Writes are transactional, with commits
at configured checkpoints and at completed acquisition phases.

**Functions:**

Name | Description
---- | -----------
[`cached_wikidata`](#GeoVectorTools.wikipedia.Wikipedia.cached_wikidata) | Return one cached Wikidata entity by QID.
[`cached_wikipedia`](#GeoVectorTools.wikipedia.Wikipedia.cached_wikipedia) | Return one cached Wikipedia entry using canonical cache identity.
[`cached_wikipedia_for_wikidata`](#GeoVectorTools.wikipedia.Wikipedia.cached_wikipedia_for_wikidata) | Resolve a cached Wikidata QID through its cached Wikipedia sitelink.
[`load`](#GeoVectorTools.wikipedia.Wikipedia.load) | Open the existing SQLite cache, never creating a new database.
[`lookup`](#GeoVectorTools.wikipedia.Wikipedia.lookup) | Convenience wrapper for one lookup; bulk work should use lookup_many().
[`lookup_many`](#GeoVectorTools.wikipedia.Wikipedia.lookup_many) | Resolve an arbitrary stream of cache keys using internal API batching.
[`save`](#GeoVectorTools.wikipedia.Wikipedia.save) | Commit pending SQLite changes at an acquisition checkpoint.
[`stats_snapshot`](#GeoVectorTools.wikipedia.Wikipedia.stats_snapshot) | Return cumulative acquisition counters for phase-level reporting.

##### `GeoVectorTools.wikipedia.Wikipedia.cached_wikidata`

```python
cached_wikidata(qid: str) -> WikidataEntry | None
```

Return one cached Wikidata entity by QID.

This is a read-only cache operation. It never performs HTTP requests and
never mutates the cache.

##### `GeoVectorTools.wikipedia.Wikipedia.cached_wikipedia`

```python
cached_wikipedia(lang: str, requested_title: str) -> tuple[str, WikipediaEntry | None]
```

Return one cached Wikipedia entry using canonical cache identity.

This is a read-only cache operation. It never performs HTTP requests and
never mutates the cache.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`lang` | <code>[str](#str)</code> | Wikipedia language code. | *required*
`requested_title` | <code>[str](#str)</code> | Logical Wikipedia title supplied by the caller. | *required*

**Returns:**

Type | Description
---- | -----------
<code>[str](#str)</code> | The canonical cache key and cached entry, or the canonical cache key
<code>[WikipediaEntry](#GeoVectorTools.wikipedia.WikipediaEntry) \| None</code> | and ``None`` when the title is not present.

##### `GeoVectorTools.wikipedia.Wikipedia.cached_wikipedia_for_wikidata`

```python
cached_wikipedia_for_wikidata(qid: str, *, lang: str = 'en') -> tuple[str, WikipediaEntry | None]
```

Resolve a cached Wikidata QID through its cached Wikipedia sitelink.

The Wikidata entity must already be present in the cache. For English,
``enwiki_title`` is used. Other languages are not currently represented
in the Wikidata cache schema, so only ``en`` is supported.

This is a read-only cache operation. It never performs HTTP requests and
never mutates the cache.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`qid` | <code>[str](#str)</code> | Wikidata entity ID. | *required*
`lang` | <code>[str](#str)</code> | Wikipedia language code. Only ``en`` is currently supported. | <code>'en'</code>

**Returns:**

Type | Description
---- | -----------
<code>[str](#str)</code> | The canonical Wikipedia cache key and cached Wikipedia entry. If the
<code>[WikipediaEntry](#GeoVectorTools.wikipedia.WikipediaEntry) \| None</code> | Wikidata entity, sitelink, or Wikipedia page is absent, returns an
<code>[tuple](#tuple)[[str](#str), [WikipediaEntry](#GeoVectorTools.wikipedia.WikipediaEntry) \| None]</code> | empty key when no sitelink exists, otherwise the canonical key and
<code>[tuple](#tuple)[[str](#str), [WikipediaEntry](#GeoVectorTools.wikipedia.WikipediaEntry) \| None]</code> | ``None``.

##### `GeoVectorTools.wikipedia.Wikipedia.load`

```python
load() -> None
```

Open the existing SQLite cache, never creating a new database.

##### `GeoVectorTools.wikipedia.Wikipedia.lookup`

```python
lookup(key: str) -> WikipediaEntry | None
```

Convenience wrapper for one lookup; bulk work should use lookup_many().

##### `GeoVectorTools.wikipedia.Wikipedia.lookup_many`

```python
lookup_many(keys: Iterable[str], *, force_keys: Set[str] | None = None) -> Iterator[tuple[str, WikipediaEntry | None]]
```

Resolve an arbitrary stream of cache keys using internal API batching.

Cache hits are yielded as soon as they are encountered. Exact-title misses
are accumulated by language and requested in batches of ``BATCH_SIZE``.
The final partial batch for each language is sent only after the input
iterable is exhausted.

Fallback ``intitle:`` search is deliberately not part of the bulk protocol.
When enabled it remains a sequential per-title operation and a warning is
emitted once so its performance cost is visible.

force_keys contains logical language-prefixed titles. A forced title bypasses
a cached positive or negative result once, without deleting that result.

##### `GeoVectorTools.wikipedia.Wikipedia.save`

```python
save() -> None
```

Commit pending SQLite changes at an acquisition checkpoint.

##### `GeoVectorTools.wikipedia.Wikipedia.stats_snapshot`

```python
stats_snapshot() -> dict[str, int]
```

Return cumulative acquisition counters for phase-level reporting.

#### `GeoVectorTools.wikipedia.fetch_wikidata_entities_sqlite`

```python
fetch_wikidata_entities_sqlite(qids: Set[str], repository: WikiCacheRepository, headers: Dict[str, str], dry_run: bool = False, *, phase_name: str = 'LookupWikidata', fail_on_miss: bool = False) -> None
```

Existing Wikidata acquisition rules with indexed reads and incremental writes.

In fail_on_miss mode the requested cache is never modified and HTTP is forbidden.

### `GeoVectorTools.yaml_config`

**Functions:**

Name | Description
---- | -----------
[`format_cerberus_errors`](#GeoVectorTools.yaml_config.format_cerberus_errors) | Recursively format Cerberus validation errors for display.
[`read_config`](#GeoVectorTools.yaml_config.read_config) | Load and validate a YAML configuration file against a Cerberus schema.

#### `GeoVectorTools.yaml_config.format_cerberus_errors`

```python
format_cerberus_errors(errors: Dict[str, Union[List, Dict]], prefix: str = '') -> List[str]
```

Recursively format Cerberus validation errors for display.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`errors` | <code>[dict](#dict)</code> | Nested error dictionary from cerberus.errors. | *required*
`prefix` | <code>[str](#str)</code> | Field path prefix used for nested keys. | <code>''</code>

**Returns:**

Type | Description
---- | -----------
<code>[List](#typing.List)[[str](#str)]</code> | list[str]: Flattened list of error messages.

#### `GeoVectorTools.yaml_config.read_config`

```python
read_config(config_file: Path, schema: Dict) -> dict
```

Load and validate a YAML configuration file against a Cerberus schema.

**Parameters:**

Name | Type | Description | Default
---- | ---- | ----------- | -------
`config_file` | <code>[Path](#pathlib.Path)</code> | Path to the YAML configuration file. | *required*
`schema` | <code>[dict](#dict)</code> | Cerberus schema to validate against. | *required*

**Returns:**

Name | Type | Description
---- | ---- | -----------
`dict` | <code>[dict](#dict)</code> | Parsed YAML content if valid.

**Raises:**

Type | Description
---- | -----------
<code>[FileNotFoundError](#FileNotFoundError)</code> | If the YAML file does not exist.
<code>[ValueError](#ValueError)</code> | If the YAML file fails schema validation.

