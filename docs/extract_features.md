# PostGIS feature extractor — initial tick

Install `PyYAML` and `psycopg` 3 (`pip install 'psycopg[binary]' PyYAML`). Place `extract_features.py` and `feature_normalization.py` together in `TileWorks/`, alongside the updated `vector_layer_config.py` validator.

The VectorLayers `extraction.profiles.base_features` contract now accepts `tag_fields`, a list of explicitly approved hstore keys; `output_fields` continues to refer only to columns exposed by the view. Neither raw `tags` nor any enrichment fields are exported directly. `osm_id`/`fault_id`, `name`, `lat`, and `lon` are emitted automatically.

Example:

```yaml
extraction:
  profiles:
    base_features:
      output_fields: [name, class, subclass]
      tag_fields: [ele, wikipedia, wikidata]
```

Run:

```sh
python3 -m TileWorks.extract_features \
  --config config/omt_peaks.yml \
  --profile base_features \
  --bbox=-126,24.5,-102,50 \
  --database 'host=localhost port=5432 dbname=gis' \
  --output build/uswest/interim/uswest_peaks_base_features.csv
```

The output directory must exist. The source view must be published, with `tags` available for OSM-backed categories. The view owns eligibility; the extractor adds the intersection extent filter against `original_way`, and obtains coordinates from `map_way`.

The current normalizer treats `ele` as meters (supports `ft`, `feet`, `m`, `meters` explicitly) and `population` as a nonnegative integer. Other allowed tag values are retained as raw strings. Invalid numerics become missing with a warning count, never zero. Extend `feature_normalization.py` for additional canonical data types rather than changing query logic.

**Not part of this tick:** database integration tests against your live PostGIS, large-scale performance and LiteBuild wiring. Run a small-region experiment first and verify stable `osm_id`/`fault_id` and mixed geometries. The extractor requires a non-antimeridian-crossing geographic bounding box.

The supplied `omt_*_2.yml` files are example modified configurations based on the earlier uploaded snapshots. Review them against your current working copies before replacing anything; they intentionally retain existing view fields (including peaks' `ele`, `wikipedia`, `wikidata`, and `prominence`) to avoid PostgreSQL `CREATE OR REPLACE VIEW` column-removal issues. Adding `tags` to each OSM view remains necessary. The extraction profile deliberately excludes `prominence` regardless of what the view exposes.

The updated `vector_layer_config_3.py` is the existing strict validator with the `tag_fields` profile option added. Install it as `TileWorks/vector_layer_config.py` after reviewing the diff; the publisher's validation must recognize the new option to generate/publish the YAML files.
