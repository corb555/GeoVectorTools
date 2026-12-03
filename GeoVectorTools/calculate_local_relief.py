#!/usr/bin/env python3
"""Calculate DEM-derived local relief around points in a CSV.

Each requested annulus supplies the median and 25th-percentile relief above
surrounding terrain, useful for buttes, towers, and isolated mountains.
"""
from __future__ import annotations

import argparse
import csv
from pathlib import Path
from tqdm import tqdm

from dem_raster import (DemRaster, ReliefRing, count_csv_rows, format_elevation,
                        iter_rows, parse_coordinate, require_columns)

DEFAULT_LAT_COLUMN = "lat"
DEFAULT_LON_COLUMN = "lon"
DEFAULT_LOCAL_RELIEF_INNER_RADIUS_M = 500.0
DEFAULT_LOCAL_RELIEF_OUTER_RADIUS_M = 1500.0
DEFAULT_MINIMUM_VALID_FRACTION = 0.70
DEFAULT_RELIEF_COLUMN_PREFIX = "local_relief"

def add_local_relief(
    input_csv: Path,
    dem_path: Path,
    output_csv: Path,
    *,
    rings: tuple[ReliefRing, ...],
    minimum_valid_fraction: float = DEFAULT_MINIMUM_VALID_FRACTION,
    output_column_prefix: str = DEFAULT_RELIEF_COLUMN_PREFIX,
    lat_column: str = DEFAULT_LAT_COLUMN,
    lon_column: str = DEFAULT_LON_COLUMN,
    limit: int | None = None,
) -> None:
    """Add DEM-derived local-relief columns to a CSV.

    Args:
        input_csv: Source CSV containing latitude and longitude.
        dem_path: DEM raster used for terrain measurements.
        output_csv: Destination CSV.
        rings: Annuli used to measure surrounding terrain.
        minimum_valid_fraction: Minimum valid DEM coverage required per annulus.
        output_column_prefix: Prefix used for generated relief columns.
        lat_column: Latitude column name.
        lon_column: Longitude column name.
        limit: Optional maximum number of rows to process.
    """
    input_csv = Path(input_csv)
    dem_path = Path(dem_path)
    output_csv = Path(output_csv)

    if not rings:
        raise ValueError("At least one relief ring is required.")
    if not output_column_prefix.strip():
        raise ValueError("Local-relief output column prefix cannot be empty.")

    output_columns = [
        column
        for ring in rings
        for column in (
            f"{output_column_prefix}_{ring.output_suffix}_median",
            f"{output_column_prefix}_{ring.output_suffix}_p25",
        )
    ]
    if len(output_columns) != len(set(output_columns)):
        raise ValueError("Relief rings produce duplicate output column names.")

    row_count = count_csv_rows(input_csv)
    rows_to_process = min(row_count, limit) if limit is not None else row_count

    outside_count = 0
    summit_nodata_count = 0
    incomplete_ring_count = 0
    written_count = 0

    with (
        DemRaster(dem_path) as dem,
        input_csv.open("r", newline="", encoding="utf-8-sig") as input_handle,
        output_csv.open("w", newline="", encoding="utf-8") as output_handle,
    ):
        reader = csv.DictReader(input_handle)
        if reader.fieldnames is None:
            raise ValueError(f"CSV has no header: {input_csv}")

        require_columns(reader.fieldnames, (lat_column, lon_column))
        existing_conflicts = [
            column for column in output_columns if column in reader.fieldnames
        ]
        if existing_conflicts:
            raise ValueError(
                "Output column(s) already exist in CSV: "
                + ", ".join(existing_conflicts)
            )

        fieldnames = [*reader.fieldnames, *output_columns]
        writer = csv.DictWriter(output_handle, fieldnames=fieldnames)
        writer.writeheader()

        with tqdm(
            total=rows_to_process,
            desc="Calculating local relief",
            unit="row",
            dynamic_ncols=True,
        ) as progress:
            for row_number, row in enumerate(iter_rows(reader, limit), start=2):
                try:
                    lat = parse_coordinate(row, lat_column, row_number)
                    lon = parse_coordinate(row, lon_column, row_number)
                    summit, measurements = dem.local_relief(
                        lat,
                        lon,
                        rings,
                        minimum_valid_fraction,
                    )

                    if not summit.in_extent:
                        outside_count += 1
                        continue
                    if summit.elevation is None:
                        summit_nodata_count += 1

                    for measurement in measurements:
                        median_column = (
                            f"{output_column_prefix}_{measurement.ring.output_suffix}_median"
                        )
                        p25_column = (
                            f"{output_column_prefix}_{measurement.ring.output_suffix}_p25"
                        )

                        if (
                            measurement.median_relief_m is None
                            or measurement.p25_relief_m is None
                        ):
                            row[median_column] = ""
                            row[p25_column] = ""
                            incomplete_ring_count += 1
                        else:
                            row[median_column] = format_elevation(
                                measurement.median_relief_m
                            )
                            row[p25_column] = format_elevation(measurement.p25_relief_m)

                    writer.writerow(row)
                    written_count += 1
                finally:
                    progress.update(1)

    print(
        "Local-relief analysis complete: "
        f"{written_count} rows written, "
        f"{outside_count} rows outside DEM removed, "
        f"{summit_nodata_count} summit NoData samples, "
        f"{incomplete_ring_count} ring measurements unavailable."
    )


def parse_relief_ring(value: str) -> ReliefRing:
    """Parse ``INNER:OUTER`` meters into a :class:`ReliefRing`."""
    try:
        inner_text, outer_text = value.split(":", maxsplit=1)
        return ReliefRing(float(inner_text), float(outer_text))
    except (TypeError, ValueError) as exc:
        raise argparse.ArgumentTypeError(
            "Relief ring must be INNER:OUTER in meters, for example 500:1500."
        ) from exc


def parse_args() -> argparse.Namespace:
    """Parse the local-relief command line."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_csv", type=Path)
    parser.add_argument("dem", type=Path)
    parser.add_argument("output_csv", type=Path)
    parser.add_argument("--lat-column", default=DEFAULT_LAT_COLUMN)
    parser.add_argument("--lon-column", default=DEFAULT_LON_COLUMN)
    parser.add_argument("--ring", dest="rings", action="append", type=parse_relief_ring,
                        help="Annulus INNER:OUTER meters; may be repeated (default 500:1500).")
    parser.add_argument("--minimum-valid-fraction", type=float,
                        default=DEFAULT_MINIMUM_VALID_FRACTION)
    parser.add_argument("--relief-column-prefix", default=DEFAULT_RELIEF_COLUMN_PREFIX)
    parser.add_argument("--limit", type=int, help="Process only the first N data rows.")
    args = parser.parse_args()
    if args.limit is not None and args.limit <= 0:
        parser.error("--limit must be greater than zero.")
    if not 0.0 <= args.minimum_valid_fraction <= 1.0:
        parser.error("--minimum-valid-fraction must be between 0 and 1.")
    if not args.rings:
        args.rings = [ReliefRing(DEFAULT_LOCAL_RELIEF_INNER_RADIUS_M,
                                 DEFAULT_LOCAL_RELIEF_OUTER_RADIUS_M)]
    return args


def main() -> None:
    """Run the local-relief CLI."""
    args = parse_args()
    add_local_relief(args.input_csv, args.dem, args.output_csv,
                     rings=tuple(args.rings),
                     minimum_valid_fraction=args.minimum_valid_fraction,
                     output_column_prefix=args.relief_column_prefix,
                     lat_column=args.lat_column, lon_column=args.lon_column,
                     limit=args.limit)


if __name__ == "__main__":
    main()
