#!/usr/bin/env python3
"""Create a per-category enrichment CSV counting repeated single-token names.

The input is one ranking population (for example, USWest geology). Counts
are case-insensitive, include the feature itself, and are calculated only
across single-token names. Multiword and empty names are omitted from output.

Example:
    duplicate-score \
        --input build/uswest/interim/uswest_geology_base_features.csv \
        --id-column osm_id \
        --output data/external/uswest_geology_duplicate_score_enrich.csv \
        --verbose
"""

from __future__ import annotations

import argparse
from collections import Counter
import csv
from pathlib import Path
import sys
import tempfile
import os




def canonical_single_token(value: str | None) -> str | None:
    """Return normalized one-word name, or None for missing/multiword names."""
    if value is None:
        return None
    parts = value.split()
    return parts[0].casefold() if len(parts) == 1 else None


def create_enrichment(input_path: Path, output_path: Path, id_column: str, verbose: bool) -> None:
    if input_path.resolve() == output_path.resolve():
        raise ValueError("Input and output paths must be different")
    if not input_path.is_file():
        raise ValueError(f"Input CSV not found: {input_path}")

    selected: list[tuple[str, str, str]] = []  # (id, original name, normalized name)
    counts: Counter[str] = Counter()
    all_ids: set[str] = set()
    rows_read = 0

    with input_path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if not reader.fieldnames:
            raise ValueError(f"Input has no CSV header: {input_path}")
        required = [id_column, "name"]
        missing = [column for column in required if column not in reader.fieldnames]
        if missing:
            raise ValueError(f"Missing required column(s): {', '.join(missing)}. Available: {', '.join(reader.fieldnames)}")
        if len(set(reader.fieldnames)) != len(reader.fieldnames):
            raise ValueError("Input CSV contains duplicate column headers")

        for line_no, row in enumerate(reader, start=2):
            rows_read += 1
            if None in row:
                raise ValueError(f"Malformed CSV row at line {line_no}: too many fields")
            feature_id = (row[id_column] or "").strip()
            if not feature_id:
                raise ValueError(f"Missing {id_column!r} at line {line_no}")
            if feature_id in all_ids:
                raise ValueError(f"Duplicate {id_column} {feature_id!r} at line {line_no}")
            all_ids.add(feature_id)
            name = (row["name"] or "").strip()
            token = canonical_single_token(name)
            if token is not None:
                selected.append((feature_id, name, token))
                counts[token] += 1

    output_path.parent.mkdir(parents=True, exist_ok=True)
    # Write atomically: failed writes must not leave a partial enrichment.
    tmp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            "w", encoding="utf-8", newline="", prefix=f".{output_path.name}.",
            suffix=".tmp", dir=output_path.parent, delete=False
        ) as file:
            tmp_path = Path(file.name)
            writer = csv.writer(file)
            writer.writerow([id_column, "name", "duplicate_count"])
            for feature_id, name, token in selected:
                writer.writerow([feature_id, name, counts[token]])
        os.replace(tmp_path, output_path)
    finally:
        if tmp_path is not None:
            tmp_path.unlink(missing_ok=True)

    print(f"Input: {input_path} ({rows_read:,} features)")
    print(f"Output: {output_path} ({len(selected):,} single-token features)")
    print(f"Distinct single-token names: {len(counts):,}")
    print(f"Features with repeated names: {sum(counts[name] for name in counts if counts[name] > 1):,}")
    if verbose:
        print("Most repeated single-token names:")
        for name, count in counts.most_common(50):
            if count <= 1:
                break
            print(f"  {count:>7,}  {name}")


def add_cli_arguments(parser: argparse.ArgumentParser) -> None:
    """Register operation-specific command-line arguments."""
    parser.add_argument("--input", required=True, type=Path, help="Base features CSV for one ranking category")
    parser.add_argument("--id-column", default="osm_id", help="Primary key column (default: osm_id)")
    parser.add_argument("--output", required=True, type=Path, help="Enrichment CSV to create")


def execute_cli(args: argparse.Namespace) -> int | None:
    """Execute the operation with parsed arguments and return its original status."""
    try:
        create_enrichment(args.input, args.output, args.id_column, args.verbose)
    except (OSError, ValueError, csv.Error) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 0
