# enrich_features.py
"""Merge named enrichment CSVs into a base CSV.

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
"""
import argparse
import logging
import os
import sys
import tempfile
from pathlib import Path
from typing import Any

import pandas as pd
import yaml

LOGGER = logging.getLogger(__name__)


def read_features_csv(path: Path, id_column: str, *, role: str) -> pd.DataFrame:
    """Read a joinable CSV, explaining empty files and missing ID headers."""
    try:
        frame = pd.read_csv(path, dtype={id_column: str})
    except pd.errors.EmptyDataError as exc:
        raise ValueError(
            f"{role} '{path}' has no CSV header or readable columns "
            "(it may be empty or contain only blank lines). "
            "Check the upstream generating step: it must write a header row "
            "even when there are zero data records."
        ) from exc
    except pd.errors.ParserError as exc:
        raise ValueError(f"{role} '{path}' is not a valid CSV: {exc}") from exc

    if id_column not in frame.columns:
        raise ValueError(
            f"{role} '{path}' is missing configured join column '{id_column}'. "
            f"Available columns: {list(frame.columns)}. "
            "Check the generating step or the configuration's id_column."
        )
    return frame


def write_csv_atomically(frame: pd.DataFrame, path: Path) -> None:
    """Publish a complete CSV only after writing it successfully."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", newline="",
            dir=path.parent, prefix=f".{path.name}.", suffix=".tmp", delete=False,
        ) as output:
            temporary = Path(output.name)
            frame.to_csv(output, index=False)
            output.flush()
            os.fsync(output.fileno())
        os.replace(temporary, path)
        temporary = None
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def read_merge_configuration(path: Path) -> dict[str, Any]:
    """Load a merge-only YAML; reject accidental extraction configurations."""
    try:
        with path.open("r", encoding="utf-8") as stream:
            config = yaml.safe_load(stream)
    except yaml.YAMLError as exc:
        raise ValueError(f"Invalid YAML in '{path}': {exc}") from exc

    if not isinstance(config, dict):
        raise ValueError(f"Configuration '{path}' must contain a YAML mapping")

    # Keep the extraction and merge configurations independent. In particular,
    # accidentally using *_features.yml here must fail rather than linking an
    # enrichment edit to the expensive OSM extraction step.
    extraction_keys = sorted(set(config) & {"osm_filter", "features", "extract_osm"})
    if extraction_keys or config.get("config_type") == "Features":
        raise ValueError(
            f"Configuration '{path}' is an OSM extraction Features configuration "
            f"(extraction settings: {extraction_keys or ['config_type: Features']}). "
            "EnrichFeatures requires a separate merge YAML with only 'id_column' "
            "and named 'enrichment' rules, e.g. '<category>_enrichment.yml'. "
            "Update EnrichFeatures.INPUTS in LiteBuild to use that file; "
            "do not add merge settings to the GeoVectorTools configuration."
        )
    if not isinstance(config.get("id_column"), str) or not config["id_column"].strip():
        raise ValueError(f"Configuration '{path}' requires a nonempty 'id_column' string")
    if "enrichment" not in config:
        raise ValueError(
            f"Configuration '{path}' is missing required 'enrichment' section. "
            "Add an 'enrichment:' mapping with one entry per named CSV, "
            "for example: enrichment: {name_score: {columns: [name_score], mode: safe}}"
        )
    if not isinstance(config["enrichment"], dict) or not config["enrichment"]:
        raise ValueError(
            f"Configuration '{path}' requires a nonempty 'enrichment' mapping "
            "of NAME to {columns: [...], mode: safe|overwrite}."
        )
    return config




def resolve_enrichment_inputs(
    arguments: list[str], configuration: dict[str, Any]
) -> list[dict[str, Any]]:
    """Associate ``--enrichment NAME=FILE`` arguments with YAML rules by name.

    The YAML ``enrichment`` mapping supplies merge columns and update modes;
    paths come only from the CLI. Order and filename conventions have no meaning.
    Each configured name requires one supplied input. Additional named inputs
    are permitted but never opened or validated. Duplicate CLI names, missing
    selected names, or invalid selected rules fail before output is written.
    """
    rules = configuration["enrichment"]
    supplied: dict[str, Path] = {}
    for argument in arguments:
        name, separator, filename = argument.partition("=")
        if not separator or not name.strip() or not filename.strip():
            raise ValueError(
                f"Invalid --enrichment {argument!r}; expected NAME=FILE "
                "(e.g. --enrichment name_score=path/to/name.csv)."
            )
        name = name.strip()
        if name in supplied:
            raise ValueError(f"Duplicate --enrichment name {name!r}; supply each name once")
        supplied[name] = Path(filename)

    expected = set(rules)
    provided = set(supplied)
    missing = sorted(expected - provided)
    if missing:
        raise ValueError(
            "Missing  enrichment(s): "
            + ", ".join(missing)
            + ". Available names: " + ", ".join(sorted(provided))
        )

    ignored = sorted(provided - expected)
    if ignored:
        LOGGER.debug("Ignoring %d unselected enrichment(s): %s", len(ignored), ", ".join(ignored))

    seen_paths: set[Path] = set()
    resolved: list[dict[str, Any]] = []
    for name, rule in rules.items():
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Every  enrichment name must be a nonempty string")
        if not isinstance(rule, dict):
            raise ValueError(f" enrichment.{name} must be a mapping")
        columns = rule.get("columns")
        mode = rule.get("mode", "safe")
        if (not isinstance(columns, list) or not columns or
                not all(isinstance(col, str) and col.strip() for col in columns)):
            raise ValueError(f" enrichment.{name}.columns must be a nonempty list of column names")
        if len(set(columns)) != len(columns):
            raise ValueError(f" enrichment.{name}.columns contains duplicate names")
        if mode not in ("safe", "overwrite"):
            raise ValueError(f" enrichment.{name}.mode must be 'safe' or 'overwrite'")
        path = supplied[name]
        normalized_path = path.resolve(strict=False)
        if normalized_path in seen_paths:
            raise ValueError(f"CSV '{path}' was supplied for more than one enrichment name")
        seen_paths.add(normalized_path)
        if not path.is_file():
            raise FileNotFoundError(f"CSV for enrichment '{name}' does not exist: {path}")
        resolved.append({"name": name, "path": path, "columns": columns, "mode": mode})
    return resolved


def add_cli_arguments(parser: argparse.ArgumentParser) -> None:
    """Register operation-specific command-line arguments."""
    parser.add_argument("--input", required=True, type=Path,
                        help="Base CSV whose rows are retained.")
    parser.add_argument("--config", required=True, type=Path,
                        help="Standalone merge YAML (e.g. geysers_enrichment.yml) with id_column and named enrichment rules.")
    parser.add_argument("--output", required=True, type=Path,
                        help="Merged output CSV.")
    parser.add_argument("--enrichment", action="append", default=[], metavar="NAME=FILE",
                        help="Available named enrichment CSV; YAML selects which names to merge.")


def execute_cli(args: argparse.Namespace) -> int | None:
    """Execute the operation with parsed arguments and return its original status."""
    logging.basicConfig(level=logging.DEBUG if args.verbose else logging.INFO,
                        format="%(message)s")

    if not args.enrichment:
        LOGGER.error(
            "❌ ERROR Missing required --enrichment NAME=FILE argument(s). "
            "Supply named CSVs, including every entry in the YAML 'enrichment' section; "
            "example: --enrichment name_score=data/name_score.csv"
        )
        return 1

    try:
        LOGGER.debug("Loading configuration: %s", args.config)
        configuration = read_merge_configuration(args.config)
        enrichment_params = resolve_enrichment_inputs(args.enrichment, configuration)
        LOGGER.debug("Loading base CSV: %s", args.input)
        base_df = read_features_csv(args.input, configuration["id_column"], role="Base CSV")
        id_column = configuration["id_column"]
    except (OSError, ValueError) as exc:
        LOGGER.error("❌ ERROR  %s", exc)
        return 1

    errors: list[str] = []
    enriched_df = base_df.copy()
    LOGGER.debug("Merging %d enrichment CSV(s)", len(enrichment_params))

    for params in enrichment_params:
        path = params['path']
        columns_to_merge = params['columns']
        # --- Read the update mode from the config ---
        update_mode = params.get('mode', 'safe')  # Default to 'safe' if not specified

        try:
            LOGGER.debug("Loading enrichment file: %s (mode: %s)", path.name, update_mode)
            enhancement_df = read_features_csv(path, id_column, role="Enrichment CSV")

            # The enrichment join must be one-to-one on the configured ID.
            if enhancement_df[id_column].duplicated().any():
                duplicates = enhancement_df.loc[
                    enhancement_df[id_column].duplicated(), id_column].unique()

                raise ValueError(
                    f"Enrichment CSV '{path}' contains duplicate join IDs in "
                    f"'{id_column}' (examples: {list(duplicates[:5])}). "
                    "The enrichment join must be one-to-one; fix the generating step."
                )

            missing_columns = [col for col in columns_to_merge if col not in enhancement_df.columns]
            if missing_columns:
                raise ValueError(
                    f"Enrichment CSV '{path}' is missing configured merge column(s): "
                    f"{missing_columns}. Available columns: {list(enhancement_df.columns)}."
                )

            merge_cols = [id_column] + columns_to_merge
            merge_cols = sorted(list(set(merge_cols)))

            merged_df = pd.merge(enriched_df, enhancement_df[merge_cols], on=id_column,
                how='left', suffixes=('', '_new'))

            # --- Conditional Overwrite Logic ---
            for col in columns_to_merge:
                new_col_name = f"{col}_new"
                if new_col_name in merged_df.columns:
                    if update_mode == 'overwrite':
                        # Mode 1: Overwrite all values.
                        # Use the new value if it exists, otherwise keep the old one.
                        merged_df[col] = merged_df[new_col_name].fillna(merged_df[col])
                    else:  # Default 'safe' mode
                        # Mode 2: Only update if the original value is null/zero/empty.
                        # Create a mask for rows that need updating.

                        # Check for nulls (NaN)
                        is_null = merged_df[col].isnull()
                        # Check for zeros (if numeric)
                        is_zero = pd.to_numeric(merged_df[col], errors='coerce').eq(0)
                        # Check for empty strings (if object/string)
                        is_empty = (merged_df[col].astype(str).str.strip() == '')

                        # Combine conditions: update if original is null, zero, or empty.
                        update_mask = is_null | is_zero | is_empty

                        # Use the mask to update only the targeted rows.
                        merged_df.loc[update_mask, col] = merged_df[new_col_name]

                    # Drop the temporary '_new' column
                    merged_df.drop(columns=[new_col_name], inplace=True)

            enriched_df = merged_df
            LOGGER.info(f"Merged column(s): {columns_to_merge} from {path.name}" )

        except (FileNotFoundError, ValueError, KeyError, pd.errors.ParserError, OSError) as exc:
            LOGGER.error("❌ ERROR processing enrichment file '%s': %s", path, exc)
            errors.append(str(path))

    if errors:
        LOGGER.error(
            "❌ ERROR: %d enrichment file(s) failed. Output NOT written: %s. "
            "Failed inputs: %s",
            len(errors), args.output, ", ".join(errors),
        )
        return 1

    try:
        write_csv_atomically(enriched_df, args.output)
    except (OSError, ValueError) as exc:
        LOGGER.error("❌ ERROR saving enriched output CSV '%s': %s", args.output, exc)
        return 1
    LOGGER.info("Enrichment complete: %s rows, %s columns -> %s",
                len(enriched_df), len(enriched_df.columns), args.output)
    return 0
