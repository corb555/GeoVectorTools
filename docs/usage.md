# GeoVectorTools command reference

Version: 0.5

<!-- Generated; do not edit. -->

Geographic vector processing and feature enrichment utilities.

**Incomplete reference:** Some source documentation or commands could not be audited. See the audit report.

## General usage

```text
geo-vector --help
geo-vector COMMAND --help
```

Use `-v` or `--verbose` to enable verbose logging (before the command name for global logging).

## Contents

- Feature enrichment
  - [duplicate_score](#command-duplicate_score)
  - [enrich_features](#command-enrich_features)
  - [geo_fuzzy_match](#command-geo_fuzzy_match)
  - [spatial_match](#command-spatial_match)
- OSM processing
  - [align_osm](#command-align_osm)
  - [calc_latlon](#command-calc_latlon)
  - [extract_osm](#command-extract_osm)
  - [osm_gpkg_reclassify](#command-osm_gpkg_reclassify)
  - [osm_to_gpkg](#command-osm_to_gpkg)
  - [publish_osm](#command-publish_osm)
- Terrain and hydrology
  - [lake_synthetic_depth](#command-lake_synthetic_depth)
  - [lakeshore_slope](#command-lakeshore_slope)
  - [render_lake_depth](#command-render_lake_depth)
  - [river_rasterize](#command-river_rasterize)
  - [validate_elevation](#command-validate_elevation)
- Vector and database processing
  - [extract_features](#command-extract_features)
  - [extract_gpkg](#command-extract_gpkg)
  - [gpkg_calc](#command-gpkg_calc)
- Wikipedia enrichment
  - [cache_wikipedia](#command-cache_wikipedia)
  - [import_wikipedia](#command-import_wikipedia)
  - [match_wikipedia](#command-match_wikipedia)
  - [wiki_categories](#command-wiki_categories)

## Feature enrichment

<a id="command-duplicate_score"></a>
### `duplicate_score`

Create a per-category enrichment CSV counting repeated single-token names.

The input is one ranking population (for example, USWest geology). Counts are case-insensitive, include the feature itself, and are calculated only across single-token names. Multiword and empty names are omitted from output.

#### Syntax

```text
geo-vector duplicate_score [-h] [-v] --input INPUT [--id-column ID_COLUMN]
                                  --output OUTPUT
```

#### Arguments

| Argument | Type | Default | Description |
|---|---|---|---|
| `--input` | path | **Required** | *Undocumented in source.* |
| `--id-column` | text | 'osm_id' | *Undocumented in source.* |
| `--output` | path | **Required** | *Undocumented in source.* |

<a id="command-enrich_features"></a>
### `enrich_features`

Merge named enrichment CSVs into a base CSV.

Use `--input` for the base CSV, `--config` for YAML merge rules, and repeated `--enrichment NAME=FILE` arguments for available enrichment CSVs. The configuration selects which named files to merge, which columns to use, and their `safe`/`overwrite` update modes. Unselected files are ignored without being opened or validated; CLI argument order and filenames do not select merge behavior. The standalone merge configuration needs only `id_column` and a nonempty `enrichment` mapping. It must not contain upstream extraction settings; extraction and merging have separate inputs.

All joins use the configured ID and preserve base rows. Missing selected files, malformed selected CSVs, duplicate enrichment IDs, and missing columns are errors. Header-only CSVs are valid; output is written atomically after successful merges. The utility is independent of the caller and of the CSVs' subject matter.

#### Syntax

```text
geo-vector enrich_features [-h] [-v] --input INPUT --config CONFIG --output OUTPUT
                                  [--enrichment NAME=FILE]
```

#### Arguments

| Argument | Type | Default | Description |
|---|---|---|---|
| `--input` | path | **Required** | *Undocumented in source.* |
| `--config` | path | **Required** | *Undocumented in source.* |
| `--output` | path | **Required** | *Undocumented in source.* |
| `--enrichment` | text | [] | *Undocumented in source.* (repeatable). |

<a id="command-geo_fuzzy_match"></a>
### `geo_fuzzy_match`

**Documentation unavailable:** This command could not be audited. See the audit report.

<a id="command-spatial_match"></a>
### `spatial_match`

Command-line entry point for generic spatial matching. Given two lists of points, match the external points to feature points using a spatial join and fuzzy text matching.

#### Syntax

```text
geo-vector spatial_match [-h] [-v] [--config CONFIG] [--db-config DB_CONFIG]
                                [--output OUTPUT] [--touch-only]
                                [--external-output EXTERNAL_OUTPUT]
                                features_name external_name {CONUS,USWEST}
```

#### Arguments

| Argument | Type | Default | Description |
|---|---|---|---|
| `features_name` | text | **Required** | *Undocumented in source.* |
| `external_name` | text | **Required** | *Undocumented in source.* |
| `extent_name` | value | **Required** | *Undocumented in source.* Choices: 'CONUS', 'USWEST'. |
| `--config` | text | 'spatial_match.yml' | *Undocumented in source.* |
| `--db-config` | text | 'config/db_config.yml' | *Undocumented in source.* |
| `--output` | path | None | *Undocumented in source.* |
| `--touch-only` | flag | False | *Undocumented in source.* |
| `--external-output` | path | None | *Undocumented in source.* |

## OSM processing

<a id="command-align_osm"></a>
### `align_osm`

Extract OSM data covering the geographic extent of a template DEM.

The DEM may use any Rasterio-supported CRS. Its bounds are transformed to an EPSG:4326 longitude/latitude bounding box for `osmium extract`. The result is an OSM extract, not a geometrically clipped or raster-aligned dataset.

#### Syntax

```text
geo-vector align_osm [-h] [-v] [--overwrite] source template output
```

#### Arguments

| Argument | Type | Default | Description |
|---|---|---|---|
| `source` | path | **Required** | *Undocumented in source.* |
| `template` | path | **Required** | *Undocumented in source.* |
| `output` | path | **Required** | *Undocumented in source.* |
| `--overwrite` | flag | False | *Undocumented in source.* |

<a id="command-calc_latlon"></a>
### `calc_latlon`

calc_latlon.py

This script reads an OpenStreetMap (OSM) file, extracts polygon AND linestring features to geojson, calculates their area/length and centroid (latitude/longitude), and exports the results to a CSV file.

#### Syntax

```text
geo-vector calc_latlon [-h] [-v] --osm-file OSM_FILE --config CONFIG --output OUTPUT
                              --build-dir BUILD_DIR
```

#### Arguments

| Argument | Type | Default | Description |
|---|---|---|---|
| `--osm-file` | path | **Required** | *Undocumented in source.* |
| `--config` | path | **Required** | *Undocumented in source.* |
| `--output` | path | **Required** | *Undocumented in source.* |
| `--build-dir` | path | **Required** | *Undocumented in source.* |

<a id="command-extract_osm"></a>
### `extract_osm`

Executable script for  Pure OSM feature extraction.

This script handles command-line argument parsing and orchestrates the osm extraction process by configuring and running the ExtractOsm class. It reads an OSM file and produces a base features CSV without any external data enrichment.

#### Syntax

```text
geo-vector extract_osm [-h] [-v] --input INPUT --config CONFIG --output OUTPUT
                              [--touch-only] [--substitutions SUBSTITUTIONS]
                              [--ignore-tags IGNORE_TAGS]
```

#### Arguments

| Argument | Type | Default | Description |
|---|---|---|---|
| `--input` | path | **Required** | *Undocumented in source.* |
| `--config` | path | **Required** | *Undocumented in source.* |
| `--output` | path | **Required** | *Undocumented in source.* |
| `--touch-only` | flag | False | *Undocumented in source.* |
| `--substitutions` | path | None | *Undocumented in source.* |
| `--ignore-tags` | path | None | *Undocumented in source.* |

<a id="command-osm_gpkg_reclassify"></a>
### `osm_gpkg_reclassify`

Classify OSM GeoPackage polygons into ordered, named thematic layers.

Each source feature is inspected once. The first matching class owns it; area rejection does not fall through to another class. Empty layers are valid. Original geometry and attributes are preserved; theme_value is added.

#### Syntax

```text
geo-vector osm_gpkg_reclassify [-h] [-v] [--layer LAYER] (--config CONFIG |
                                      --export-water) [--export-layer NAME] [--no-water]
                                      [--water-min-area-m2 WATER_MIN_AREA_M2]
                                      input output
```

#### Arguments

| Argument | Type | Default | Description |
|---|---|---|---|
| `input` | path | **Required** | *Undocumented in source.* |
| `output` | path | **Required** | *Undocumented in source.* |
| `--layer` | text | None | *Undocumented in source.* |
| `--config` | path | None | *Undocumented in source.* (mutually exclusive with `--export-water`; one option in this group is required). |
| `--export-water` | flag | False | *Undocumented in source.* (mutually exclusive with `--config`; one option in this group is required). |
| `--export-layer` | text | None | *Undocumented in source.* (repeatable). |
| `--no-water` | flag | False | *Undocumented in source.* |
| `--water-min-area-m2` | number | None | *Undocumented in source.* |

<a id="command-osm_to_gpkg"></a>
### `osm_to_gpkg`

Extract OSM features into one or more validated GeoPackage layers.

OSM selection uses repeatable `--include` and `--exclude` expressions from `osmium tags-filter`. Polygon-area filtering can exempt features matching explicit `--area-exempt-tag KEY=VALUE` arguments. Exemptions are OR matches.

#### Syntax

```text
geo-vector osm_to_gpkg [-h] [-v] [--include OSMIUM_EXPR] [--exclude OSMIUM_EXPR]
                              [--layer {points,lines,multilinestrings,multipolygons,other_relations}]
                              [--name NAME] [--osm-config OSM_CONFIG] [--t-srs SRS]
                              [--no-make-valid] [--lco NAME=VALUE] [--min-area-m2 MIN_AREA_M2]
                              [--area-exempt-tag KEY=VALUE] [--empty-layer GEOMETRY]
                              [--no-water]
                              input output
```

#### Arguments

| Argument | Type | Default | Description |
|---|---|---|---|
| `input` | path | **Required** | *Undocumented in source.* |
| `output` | path | **Required** | *Undocumented in source.* |
| `--include` | text | [] | *Undocumented in source.* (repeatable). |
| `--exclude` | text | [] | *Undocumented in source.* (repeatable). |
| `--layer` | text | None | *Undocumented in source.* Choices: 'points', 'lines', 'multilinestrings', 'multipolygons', 'other_relations'. (repeatable). |
| `--name` | text | None | *Undocumented in source.* |
| `--osm-config` | path | None | *Undocumented in source.* |
| `--t-srs` | text | None | *Undocumented in source.* |
| `--no-make-valid` | flag | False | *Undocumented in source.* |
| `--lco` | text | [] | *Undocumented in source.* (repeatable). |
| `--min-area-m2` | number | None | *Undocumented in source.* |
| `--area-exempt-tag` | text | [] | *Undocumented in source.* (repeatable). |
| `--empty-layer` | text | None | *Undocumented in source.* Choices: 'Point', 'MultiPoint', 'LineString', 'MultiLineString', 'Polygon', 'MultiPolygon'. |
| `--no-water, --no_water` | flag | False | *Undocumented in source.* |

#### Examples

High-resolution water extraction:

```
geo-vector osm_to_gpkg input.osm.pbf water.gpkg             --layer multipolygons --name water --t-srs EPSG:3857             --include a/natural=water --include a/waterway=riverbank             --include a/landuse=reservoir             --exclude a/intermittent=yes --exclude 'a/seasonal!=no'             --min-area-m2 20000             --area-exempt-tag waterway=riverbank             --area-exempt-tag water=river
```

Low-resolution profile: bypass OSM extraction while producing the same
downstream layer contract (a valid empty GeoPackage):

```
geo-vector osm_to_gpkg input.osm.pbf water.gpkg             --name water --t-srs EPSG:3857 --empty-layer MultiPolygon
```

`--empty-layer` does not read the input OSM path or invoke Osmium/OGR.
It writes a valid GeoPackage containing zero features of the requested
geometry type and CRS; the existing destination is replaced on success.

<a id="command-publish_osm"></a>
### `publish_osm`

Publishes a classified OSM file to a PostGIS database using osm2pgsql.

This script acts as a safe and robust wrapper around the `osm2pgsql` command-line tool. It is designed to be called from an automated build system.

#### Syntax

```text
geo-vector publish_osm [-h] [-v] --input INPUT --carto-dir CARTO_DIR
                              [--log-level {0,1,2,3,4,5}]
```

#### Arguments

| Argument | Type | Default | Description |
|---|---|---|---|
| `--input` | path | **Required** | *Undocumented in source.* |
| `--carto-dir` | path | **Required** | *Undocumented in source.* |
| `--log-level` | integer | 5 | *Undocumented in source.* Choices: 0, 1, 2, 3, 4, 5. |

## Terrain and hydrology

<a id="command-lake_synthetic_depth"></a>
### `lake_synthetic_depth`

Generate illustrative lake and river depths from mapped water polygons.

Create a synthetic bathymetry raster when measured depth data is unavailable. Lake depths increase smoothly away from shore, with lake size and estimated shoreline slope influencing the deepest water. Choose a curved basin or a broad, flat-bottomed basin to control the resulting underwater shape.

The output is suitable for shaded or colorized cartographic water rendering, not navigation, hydrologic modeling, or measured bathymetry. Rivers receive a constant synthetic depth.

#### Syntax

```text
geo-vector lake_synthetic_depth [-h] [-v] [--layer LAYER] [--grid-m GRID_M]
                                       [--max-cells MAX_CELLS] [--depth-cap DEPTH_CAP]
                                       [--depth-scale DEPTH_SCALE]
                                       [--basin-profile {plateau,roundness}]
                                       [--plateau-ratio PLATEAU_RATIO]
                                       [--basin-roundness BASIN_ROUNDNESS]
                                       [--river-depth RIVER_DEPTH] [--skip-rivers]
                                       [--min-samples MIN_SAMPLES]
                                       [--default-slope DEFAULT_SLOPE] [--overwrite]
                                       [--overlap-policy {error,max-depth}] [--no-progress]
                                       water_gpkg lake_slopes_csv reference_dem
                                       output_depth_tif
```

#### Arguments

| Argument | Type | Default | Description |
|---|---|---|---|
| `water_gpkg` | path | **Required** | *Undocumented in source.* |
| `lake_slopes_csv` | path | **Required** | *Undocumented in source.* |
| `reference_dem` | path | **Required** | *Undocumented in source.* |
| `output_depth_tif` | path | **Required** | *Undocumented in source.* |
| `--layer` | text | 'water' | *Undocumented in source.* |
| `--grid-m` | number | 8 | *Undocumented in source.* |
| `--max-cells` | integer | 250000 | *Undocumented in source.* |
| `--depth-cap` | number | 35 | *Undocumented in source.* |
| `--depth-scale` | number | 0.3 | *Undocumented in source.* |
| `--basin-profile` | text | 'plateau' | *Undocumented in source.* Choices: 'plateau', 'roundness'. |
| `--plateau-ratio` | number | 0.55 | *Undocumented in source.* |
| `--basin-roundness` | number | 2.0 | *Undocumented in source.* |
| `--river-depth` | number | 5 | *Undocumented in source.* |
| `--skip-rivers` | flag | False | *Undocumented in source.* |
| `--min-samples` | integer | 16 | *Undocumented in source.* |
| `--default-slope` | number | 0.02 | *Undocumented in source.* |
| `--overwrite` | flag | False | *Undocumented in source.* |
| `--overlap-policy` | text | 'max-depth' | *Undocumented in source.* Choices: 'error', 'max-depth'. |
| `--no-progress` | flag | False | *Undocumented in source.* |

<a id="command-lakeshore_slope"></a>
### `lakeshore_slope`

Estimate shoreline slope for each lake polygon in a GeoPackage and output in a CSV.

Read water polygons from a GeoPackage and sample a DEM-aligned slope raster whose cell values are **degrees**. Sample points are taken outside each polygon, approximately normal to its exterior shoreline.

Write a CSV keyed by each GeoPackage feature ID (`fid`). An empty input layer produces a header-only CSV. Existing CLI flags and CSV columns are retained, including legacy fields that no longer describe rings. Potential cleanup:

Item    Cleanup ring_pixel_count        Rename to sample_positions_in_raster --outer-m       Remove --debug-gpkg    Remove --inner-m       Keep; it controls the landward offset

#### Syntax

```text
geo-vector lakeshore_slope [-h] [-v] [--layer LAYER] [--samples SAMPLES]
                                  [--inner-m INNER_M] [--outer-m OUTER_M]
                                  [--min-valid-fraction MIN_VALID_FRACTION]
                                  [--min-samples MIN_SAMPLES] [--debug-gpkg DEBUG_GPKG]
                                  [--no-progress]
                                  input_gpkg slope_raster output_csv
```

#### Arguments

| Argument | Type | Default | Description |
|---|---|---|---|
| `input_gpkg` | path | **Required** | *Undocumented in source.* |
| `slope_raster` | path | **Required** | *Undocumented in source.* |
| `output_csv` | path | **Required** | *Undocumented in source.* |
| `--layer` | text | 'water' | *Undocumented in source.* |
| `--samples` | integer | 48 | *Undocumented in source.* |
| `--inner-m` | number | None | *Undocumented in source.* |
| `--outer-m` | number | None | *Undocumented in source.* |
| `--min-valid-fraction` | number | 0.25 | *Undocumented in source.* |
| `--min-samples` | integer | 8 | *Undocumented in source.* |
| `--debug-gpkg` | path | None | *Undocumented in source.* |
| `--no-progress` | flag | False | *Undocumented in source.* |

<a id="command-render_lake_depth"></a>
### `render_lake_depth`

Render synthetic lake depths as shaded, transparent water colors.

Turn a synthetic bathymetry raster into an RGBA map layer. Configure the shallow and deep colors, their transition through the water column, and opacity to create subtle or dramatic lake-depth effects. Optional shoreline feathering softens lake edges; separate river styling keeps narrow waterways legible at map scale.

This is cartographic styling of synthetic depth, not measured bathymetry. The input depth raster can be reused with different colors and settings without regenerating the underlying lake basins.

#### Syntax

```text
geo-vector render_lake_depth [-h] [-v] [--rgb-0m RGB_0M] [--rgb-deep RGB_DEEP]
                                    [--alpha-0m ALPHA_0M] [--alpha-deep ALPHA_DEEP]
                                    [--deep-at DEEP_AT] [--gamma GAMMA]
                                    [--edge-ramp-px EDGE_RAMP_PX]
                                    [--river-width-px RIVER_WIDTH_PX]
                                    [--river-alpha RIVER_ALPHA] [--river-rgb RIVER_RGB]
                                    [--river-depth RIVER_DEPTH] [--no-progress]
                                    depth_tif output_tif
```

#### Arguments

| Argument | Type | Default | Description |
|---|---|---|---|
| `depth_tif` | path | **Required** | *Undocumented in source.* |
| `output_tif` | path | **Required** | *Undocumented in source.* |
| `--rgb-0m` | value | (51, 65, 89) | *Undocumented in source.* |
| `--rgb-deep` | value | (39, 51, 71) | *Undocumented in source.* |
| `--alpha-0m` | value | 150 | *Undocumented in source.* |
| `--alpha-deep` | value | 255 | *Undocumented in source.* |
| `--deep-at` | number | 30.0 | *Undocumented in source.* |
| `--gamma` | number | 2.8 | *Undocumented in source.* |
| `--edge-ramp-px` | number | 0.0 | *Undocumented in source.* |
| `--river-width-px` | number | 0.0 | *Undocumented in source.* |
| `--river-alpha` | value | 235 | *Undocumented in source.* |
| `--river-rgb` | value | (38, 51, 59) | *Undocumented in source.* |
| `--river-depth` | number | 5.0 | *Undocumented in source.* |
| `--no-progress` | flag | False | *Undocumented in source.* |

<a id="command-river_rasterize"></a>
### `river_rasterize`

Rasterize weighted river centerlines onto the exact grid of a reference raster.

Each river reach is assigned a geographic width by linearly scaling a numeric weight field, buffered by half that width, and rasterized as a binary mask.

The output exactly matches the reference raster's CRS, transform, extent, width, and height. River pixels are 1 by default. Unused pixels are explicitly written as 0, and 0 is also the default NoData value.

Example:

    river_rasterize.py         data/shapefiles/hydroshed/uswest_rivers.gpkg         build/Sedona/interim/Sedona_EVT_classes.tif         build/Sedona/interim/Sedona_river_mask.tif         --min-weight 20         --min-width-m 10         --max-width-m 250         --exclude-mask data/shapefiles/hydroshed/dry_basins.gpkg

Default weight mapping:

    weight 0.05 -> --min-width-m
    weight 600  -> --max-width-m

Widths are in metres, not pixels. The reference raster must therefore use a projected CRS with metre units, such as EPSG:3857.

One or more `--exclude-mask` vector files may be supplied. Their polygon geometries are unioned and removed from buffered river geometry before rasterization, so excluded areas remain background/NoData.

#### Syntax

```text
geo-vector river_rasterize [-h] [-v] [--layer LAYER] [--weight_field WEIGHT_FIELD]
                                  [--min_weight MIN_WEIGHT] [--input_min INPUT_MIN]
                                  [--input_max INPUT_MAX] [--min_width_m MIN_WIDTH_M]
                                  [--max_width_m MAX_WIDTH_M] [--burn_value BURN_VALUE]
                                  [--background_value BACKGROUND_VALUE]
                                  [--nodata_value NODATA_VALUE] [--tile_size TILE_SIZE]
                                  [--all_touched] [--exclude_mask EXCLUDE_MASK]
                                  input_gpkg reference_raster output_raster
```

#### Arguments

| Argument | Type | Default | Description |
|---|---|---|---|
| `input_gpkg` | path | **Required** | *Undocumented in source.* |
| `reference_raster` | path | **Required** | *Undocumented in source.* |
| `output_raster` | path | **Required** | *Undocumented in source.* |
| `--layer` | text | 'rivers' | *Undocumented in source.* |
| `--weight_field` | text | 'weight' | *Undocumented in source.* |
| `--min_weight` | number | None | *Undocumented in source.* |
| `--input_min` | number | 0.05 | *Undocumented in source.* |
| `--input_max` | number | 600.0 | *Undocumented in source.* |
| `--min_width_m` | number | 10.0 | *Undocumented in source.* |
| `--max_width_m` | number | 250.0 | *Undocumented in source.* |
| `--burn_value` | integer | 1 | *Undocumented in source.* |
| `--background_value` | integer | 0 | *Undocumented in source.* |
| `--nodata_value` | integer | 0 | *Undocumented in source.* |
| `--tile_size` | integer | 2048 | *Undocumented in source.* |
| `--all_touched` | flag | False | *Undocumented in source.* |
| `--exclude_mask` | path | [] | *Undocumented in source.* (repeatable). |

<a id="command-validate_elevation"></a>
### `validate_elevation`

Validate PostGIS OSM peak elevations against a DEM, with resumable batch commits.

The OSM peaks view reads tags -> 'ele', so corrections update that hstore key. The first observed original is retained in planet_osm_point.osm_ele (if NULL). Run after OSM import and before publication/extraction.

#### Syntax

```text
geo-vector validate_elevation [-h] [-v] (--db-service DB_SERVICE | --database DATABASE)
                                     --dem DEM --cache-file CACHE_FILE
                                     --marker-file MARKER_FILE [--diagnostics DIAGNOSTICS]
                                     --table TABLE [--batch-size BATCH_SIZE]
                                     [--threshold THRESHOLD] [--class CLASSES]
```

#### Arguments

| Argument | Type | Default | Description |
|---|---|---|---|
| `--db-service` | text | None | *Undocumented in source.* (mutually exclusive with `--database`; one option in this group is required). |
| `--database` | text | None | *Undocumented in source.* (mutually exclusive with `--db-service`; one option in this group is required). |
| `--dem` | path | **Required** | *Undocumented in source.* |
| `--cache-file` | path | **Required** | *Undocumented in source.* |
| `--marker-file` | path | **Required** | *Undocumented in source.* |
| `--diagnostics` | path | None | *Undocumented in source.* |
| `--table` | text | **Required** | *Undocumented in source.* |
| `--batch-size` | integer | 1000 | *Undocumented in source.* |
| `--threshold` | number | 1000 | *Undocumented in source.* |
| `--class` | text | None | *Undocumented in source.* (repeatable). |

## Vector and database processing

<a id="command-extract_features"></a>
### `extract_features`

Export a geographically bounded PostGIS category population to CSV.

Run: python -m TileWorks.extract_features --config config/omt_peaks.yml      --bbox '-126,24.5,-102,50' --database 'host=localhost dbname=gis'      --output build/peaks_base_features.csv

Requires PyYAML and psycopg 3 (pip install 'psycopg[binary]' PyYAML). View owns eligibility; profile owns exported columns; normalization is pure.

#### Syntax

```text
geo-vector extract_features [-h] [-v] --config CONFIG [--layer LAYER]
                                   [--profile PROFILE] --bbox BBOX --database DATABASE
                                   --output OUTPUT [--count-tags]
                                   [--tag-count-config TAG_COUNT_CONFIG]
```

#### Arguments

| Argument | Type | Default | Description |
|---|---|---|---|
| `--config` | text | **Required** | *Undocumented in source.* |
| `--layer` | text | None | *Undocumented in source.* |
| `--profile` | text | 'base_features' | *Undocumented in source.* |
| `--bbox` | text | **Required** | *Undocumented in source.* |
| `--database` | text | **Required** | *Undocumented in source.* |
| `--output` | text | **Required** | *Undocumented in source.* |
| `--count-tags` | flag | False | *Undocumented in source.* |
| `--tag-count-config` | path | None | *Undocumented in source.* |

<a id="command-extract_gpkg"></a>
### `extract_gpkg`

Extract GeoPackage layers to the extent and CRS of a reference raster.

#### Syntax

```text
geo-vector extract_gpkg [-h] [-v] --layer SOURCE[:DEST] [--where WHERE]
                               [--lco NAME=VALUE]
                               input_gpkg output_gpkg reference_raster
```

#### Arguments

| Argument | Type | Default | Description |
|---|---|---|---|
| `input_gpkg` | path | **Required** | *Undocumented in source.* |
| `output_gpkg` | path | **Required** | *Undocumented in source.* |
| `reference_raster` | path | **Required** | *Undocumented in source.* |
| `--layer` | value | **Required** | *Undocumented in source.* (repeatable). |
| `--where` | text | None | *Undocumented in source.* |
| `--lco` | text | None | *Undocumented in source.* (repeatable). |

<a id="command-gpkg_calc"></a>
### `gpkg_calc`

Calculate a named derived column in a GeoPackage layer.

#### Syntax

```text
geo-vector gpkg_calc [-h] [-v] --layer LAYER --column COLUMN
                            --calc {catchment_strahler}
                            input_gpkg output_gpkg
```

#### Arguments

| Argument | Type | Default | Description |
|---|---|---|---|
| `input_gpkg` | path | **Required** | *Undocumented in source.* |
| `output_gpkg` | path | **Required** | *Undocumented in source.* |
| `--layer` | text | **Required** | *Undocumented in source.* |
| `--column` | text | **Required** | *Undocumented in source.* |
| `--calc` | text | **Required** | *Undocumented in source.* Choices: 'catchment_strahler'. |

## Wikipedia enrichment

<a id="command-cache_wikipedia"></a>
### `cache_wikipedia`

Fetch raw Wikipedia/Wikidata metadata for OSM feature names.

This utility is acquisition-only. It updates a shared local JSON cache with raw Wikipedia/Wikidata facts matching the name. A separate process is used to validate whether the Wikipedia data is for the desired entity.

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

#### Syntax

```text
geo-vector cache_wikipedia [-h] [-v] [--input INPUT] [--cache-file CACHE_FILE]
                                  [--project PROJECT] [--email EMAIL] [--lang LANG]
                                  [--name-col NAME_COL] [--category-col CATEGORY_COL]
                                  [--wiki-col WIKI_COL] [--wikidata-col WIKIDATA_COL]
                                  [--preprocessing-config PREPROCESSING_CONFIG]
                                  [--marker-file MARKER_FILE] [--dry-run] [--fallback-search]
                                  [--force TITLE] [--force-file PATH] [--trace-name NAME]
                                  [--verify-cache-only]
```

#### Arguments

| Argument | Type | Default | Description |
|---|---|---|---|
| `--input` | path | None | *Undocumented in source.* |
| `--cache-file` | path | None | *Undocumented in source.* |
| `--project` | text | None | *Undocumented in source.* |
| `--email` | text | None | *Undocumented in source.* |
| `--lang` | text | 'en' | *Undocumented in source.* |
| `--name-col` | text | 'name' | *Undocumented in source.* |
| `--category-col` | text | 'category' | *Undocumented in source.* |
| `--wiki-col` | text | 'wikipedia' | *Undocumented in source.* |
| `--wikidata-col` | text | 'wikidata' | *Undocumented in source.* |
| `--preprocessing-config` | path | None | *Undocumented in source.* |
| `--marker-file` | path | None | *Undocumented in source.* |
| `--dry-run` | flag | False | *Undocumented in source.* |
| `--fallback-search` | flag | False | *Undocumented in source.* |
| `--force` | text | [] | *Undocumented in source.* (repeatable). |
| `--force-file` | path | None | *Undocumented in source.* |
| `--trace-name` | text | [] | *Undocumented in source.* (repeatable). |
| `--verify-cache-only` | flag | False | *Undocumented in source.* |

<a id="command-import_wikipedia"></a>
### `import_wikipedia`

One-time, offline migration of the schema-v2 Wikipedia JSON cache to SQLite.

The JSON source is never modified. The requested destination must not exist. The database is published only after exhaustive round-trip and index verification. This is a migration tool, NOT a JSON compatibility layer for runtime consumers.

#### Syntax

```text
geo-vector import_wikipedia [-h] [-v] --input INPUT --output OUTPUT
```

#### Arguments

| Argument | Type | Default | Description |
|---|---|---|---|
| `--input` | path | **Required** | *Undocumented in source.* |
| `--output` | path | **Required** | *Undocumented in source.* |

<a id="command-match_wikipedia"></a>
### `match_wikipedia`

Validate cached Wikipedia/Wikidata lookups and build trusted output.

This utility performs no HTTP requests and never modifies either cache.

#### Syntax

```text
geo-vector match_wikipedia [-h] [-v] --input INPUT --cache-file CACHE_FILE
                                  --category-cache CATEGORY_CACHE --category CATEGORY
                                  [--output OUTPUT] [--diagnostics DIAGNOSTICS]
                                  [--validation-config VALIDATION_CONFIG]
                                  [--preprocessing-config PREPROCESSING_CONFIG]
                                  [--inspect NAME] [--feature-id FEATURE_ID] [--lang LANG]
                                  [--id ID] [--name-col NAME_COL]
                                  [--sub-category-col SUB_CATEGORY_COL] [--wiki-col WIKI_COL]
                                  [--wikidata-col WIKIDATA_COL] [--lat-col LAT_COL]
                                  [--lon-col LON_COL]
```

#### Inputs

- Feature CSV.
- Wikipedia/Wikidata metadata cache.
- wiki_categories.json containing P31 labels and recursive P279 parents.
- Category-specific validation YAML.

#### Outputs

- *_wikipedia_enrich.csv: ACCEPT rows only; safe for unconditional
  downstream use.
- *_wikipedia_diagnostics.csv: Every attempted row with full
  validation context.
- *_wikipedia_validated.tsv: ACCEPT rows with the full resolved
  Wikipedia record plus OSM/validation provenance; includes
  normalized summary plus summary_descriptive with item-name
  and common placename boilerplate removed for text analysis.

#### Arguments

| Argument | Type | Default | Description |
|---|---|---|---|
| `--input` | path | **Required** | *Undocumented in source.* |
| `--cache-file` | path | **Required** | *Undocumented in source.* |
| `--category-cache` | path | **Required** | *Undocumented in source.* |
| `--category` | text | **Required** | *Undocumented in source.* |
| `--output` | path | None | *Undocumented in source.* |
| `--diagnostics` | path | None | *Undocumented in source.* |
| `--validation-config` | path | 'config/wiki_lookup_validation.yml' | *Undocumented in source.* |
| `--preprocessing-config` | path | 'config/wiki_lookup_preprocessing.yml' | *Undocumented in source.* |
| `--inspect` | text | None | *Undocumented in source.* |
| `--feature-id` | text | None | *Undocumented in source.* |
| `--lang` | text | 'en' | *Undocumented in source.* |
| `--id` | text | 'osm_id' | *Undocumented in source.* |
| `--name-col` | text | 'name' | *Undocumented in source.* |
| `--sub-category-col` | text | 'subclass' | *Undocumented in source.* |
| `--wiki-col` | text | 'wikipedia' | *Undocumented in source.* |
| `--wikidata-col` | text | 'wikidata' | *Undocumented in source.* |
| `--lat-col` | text | 'lat' | *Undocumented in source.* |
| `--lon-col` | text | 'lon' | *Undocumented in source.* |

<a id="command-wiki_categories"></a>
### `wiki_categories`

Build and incrementally update a local Wikidata category cache.

The utility scans the Wikidata entity section of the shared Wiki metadata cache for P31 ("instance of") QIDs, fetches each class's human-readable label and direct P279 ("subclass of") parents, then recursively resolves those parents until the discovered class graph is complete.

Cache format:

{
  "p31": {
    "Q12345": {
      "label": "stratovolcano",
      "subclass_of": ["Q8072"]
    }
  }
}

DATA INTEGRITY: Required API fields must raise if missing. Do not hide schema errors with dict.get(..., default), swallowed exceptions, or fabricated values. Optional missing data may use None/empty collections only when absence is a documented domain state.

#### Syntax

```text
geo-vector wiki_categories [-h] [-v] --metadata-cache METADATA_CACHE
                                  [--category-cache CATEGORY_CACHE] --project PROJECT
                                  --email EMAIL [--language LANGUAGE]
                                  --marker-file MARKER_FILE
```

#### Arguments

| Argument | Type | Default | Description |
|---|---|---|---|
| `--metadata-cache` | path | **Required** | *Undocumented in source.* |
| `--category-cache` | path | 'wiki_categories.json' | *Undocumented in source.* |
| `--project` | text | **Required** | *Undocumented in source.* |
| `--email` | text | **Required** | *Undocumented in source.* |
| `--language` | text | 'en' | *Undocumented in source.* |
| `--marker-file` | path | **Required** | *Undocumented in source.* |
