# Spatial Matcher

Generic preparation framework for matching an external point dataset to OSM
features.

The framework deliberately does not know about peaks, prominence, basins, or
any other domain-specific feature. A YAML configuration describes the field
roles and any simple numeric conversions required for a particular dataset.

## Current Pipeline

1. Load the feature and external CSVs and validate configured columns.
2. Assign stable external IDs, filter to the named extent, and normalize fields.
3. Build PostGIS staging tables and spatial indexes.
4. Generate, gate, and score forward and reverse candidates using distance
   and an optional numeric comparison field.
5. Select forward winners, record mutual-best status, and enforce one-to-one assignment.
6. Expand matches to otherwise-unmatched features at identical coordinates when
   reverse matching independently selects the same external record.
7. Write the final match CSV, prepared external CSV, and optional unmatched diagnostics.

## Command

The matcher is exposed through the GeoVectorTools CLI registry using
`add_cli_arguments()` and `execute_cli()`. The former standalone
`python -m spatial_matcher` entry point has been removed. Consult the registered
operation's help for its command name and arguments.

Configuration files are loaded through GeoFramework's `ConfigLoader` before
matcher-specific validation. Database connection settings are supplied via
`--db-config`.

## Generic YAML Model

```yaml
osm:
  id: osm_id
  name: item_name
  latitude: lat
  longitude: lon
  match_field: optional_osm_field

external:
  latitude: latitude
  longitude: longitude
  match_field: converted_optional_field

  retain_fields:
    - useful_external_attribute

  conversions:
    - source: source_column
      target: converted_column
      factor: 0.3048

matching:
  max_radius_m: 1000
```

A conversion always means:

```text
target = source * factor
```

The match fields are optional. If they are omitted, matching can operate
using spatial position alone.

Conversions are independent of matching. A converted field can be used only
as enrichment output, only as a match field, or both.

## Current Example

`config/kirmse_peaks.yml` configures the current prominence use case:

- OSM `ele` is the optional comparison field.
- External elevation is converted from feet to meters and used as the external
  comparison field.
- External prominence is also converted from feet to meters, but is not a
  matching criterion.
- Key-saddle coordinates are retained as enrichment/audit data.

`config/spatial_only.yml` demonstrates that the same framework can prepare a
pure lat/lon matching problem without any secondary field.
