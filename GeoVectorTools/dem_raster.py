#!/usr/bin/env python3
"""Shared DEM sampling, relief calculations, and CSV parsing helpers.

This module supports  ``validate_elevation`` and
``calculate_local_relief`` command-line utilities.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from types import TracebackType
from typing import Iterator, Self

import numpy as np
import rasterio
from pyproj import Geod, Transformer
from rasterio.io import DatasetReader
from rasterio.windows import Window, from_bounds

WGS84_CRS = "EPSG:4326"
WGS84_GEOD = Geod(ellps="WGS84")

@dataclass(frozen=True, slots=True)
class DemSample:
    """Result of sampling one coordinate from a DEM.

    Attributes:
        in_extent: Whether the coordinate lies inside the DEM raster extent.
        elevation: DEM elevation in raster units, or ``None`` for NoData.
    """

    in_extent: bool
    elevation: float | None


@dataclass(frozen=True, slots=True)
class ReliefRing:
    """Annulus used to measure surrounding terrain.

    Args:
        inner_radius_m: Radius excluded around the feature, in meters.
        outer_radius_m: Outer radius of the surrounding terrain sample, in meters.
    """

    inner_radius_m: float
    outer_radius_m: float

    def __post_init__(self) -> None:
        if self.inner_radius_m < 0:
            raise ValueError("Relief-ring inner radius must be zero or greater.")
        if self.outer_radius_m <= self.inner_radius_m:
            raise ValueError("Relief-ring outer radius must exceed inner radius.")

    @property
    def output_suffix(self) -> str:
        """Return a stable suffix suitable for an output CSV column name."""
        return f"{_format_radius(self.inner_radius_m)}_{_format_radius(self.outer_radius_m)}m"


@dataclass(frozen=True, slots=True)
class LocalReliefMeasurement:
    """Local-relief result for one annulus.

    Attributes:
        ring: Annulus used for the measurement.
        median_elevation: Median valid DEM elevation in the annulus.
        p25_elevation: 25th-percentile valid DEM elevation in the annulus.
        median_relief_m: Summit DEM elevation minus annulus median elevation.
        p25_relief_m: Summit DEM elevation minus annulus 25th-percentile elevation.
        valid_fraction: Fraction of annulus cells containing valid DEM data.
    """

    ring: ReliefRing
    median_elevation: float | None
    p25_elevation: float | None
    median_relief_m: float | None
    p25_relief_m: float | None
    valid_fraction: float


class DemRaster:
    """Open a DEM once and provide reusable coordinate-based sampling.

    The class owns the Rasterio dataset and WGS84/DEM coordinate transformers.
    Point sampling and local-relief window sampling share the same raster setup,
    extent checks, CRS handling, and NoData rules.

    Args:
        dem_path: Path to the DEM raster.

    Raises:
        ValueError: If the DEM has no CRS.
    """

    def __init__(self, dem_path: Path) -> None:
        self._dem_path = Path(dem_path)
        self._dataset: DatasetReader | None = None
        self._to_dem: Transformer | None = None
        self._to_wgs84: Transformer | None = None

    def __enter__(self) -> Self:
        dataset = rasterio.open(self._dem_path)
        if dataset.crs is None:
            dataset.close()
            raise ValueError(f"DEM has no CRS: {self._dem_path}")

        self._dataset = dataset
        self._to_dem = Transformer.from_crs(WGS84_CRS, dataset.crs, always_xy=True)
        self._to_wgs84 = Transformer.from_crs(dataset.crs, WGS84_CRS, always_xy=True)
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        if self._dataset is not None:
            self._dataset.close()
        self._dataset = None
        self._to_dem = None
        self._to_wgs84 = None

    @property
    def dataset(self) -> DatasetReader:
        """Return the open Rasterio dataset.

        Raises:
            RuntimeError: If the DEM is not open inside a context manager.
        """
        if self._dataset is None:
            raise RuntimeError("DEM is not open. Use DemRaster as a context manager.")
        return self._dataset

    def transform(self, lon: float, lat: float) -> tuple[float, float]:
        """Transform WGS84 longitude/latitude into the DEM CRS."""
        if self._to_dem is None:
            raise RuntimeError("DEM is not open. Use DemRaster as a context manager.")
        return self._to_dem.transform(lon, lat)

    def sample_lat_lon(self, lat: float, lon: float) -> DemSample:
        """Sample the DEM at a WGS84 latitude/longitude coordinate."""
        x, y = self.transform(lon, lat)
        return self.sample_xy(x, y)

    def sample_xy(self, x: float, y: float) -> DemSample:
        """Sample the DEM in raster coordinates."""
        dem = self.dataset
        row, col = dem.index(x, y)

        if row < 0 or row >= dem.height or col < 0 or col >= dem.width:
            return DemSample(in_extent=False, elevation=None)

        sampled = next(dem.sample([(x, y)], indexes=1, masked=True))[0]
        if sampled is None or getattr(sampled, "mask", False):
            return DemSample(in_extent=True, elevation=None)

        elevation = float(sampled)
        if dem.nodata is not None and elevation == dem.nodata:
            return DemSample(in_extent=True, elevation=None)

        return DemSample(in_extent=True, elevation=elevation)

    def local_relief(
        self,
        lat: float,
        lon: float,
        rings: tuple[ReliefRing, ...],
        minimum_valid_fraction: float,
    ) -> tuple[DemSample, tuple[LocalReliefMeasurement, ...]]:
        """Measure summit relief above median surrounding terrain.

        The DEM is read once using a window large enough for the largest requested
        annulus. Each ring then reuses that window. The summit itself is excluded
        by the inner radius, preventing a narrow butte or monolith from raising its
        own surrounding-terrain median.

        Args:
            lat: Feature latitude in decimal degrees.
            lon: Feature longitude in decimal degrees.
            rings: One or more annuli to measure.
            minimum_valid_fraction: Minimum fraction of annulus cells that must
                contain valid DEM values. Rings below this threshold return no
                relief measurement.

        Returns:
            A tuple containing the summit DEM sample and one measurement per ring.
            If the summit is outside the DEM or is NoData, all relief values are
            ``None``.
        """
        if not rings:
            raise ValueError("At least one relief ring is required.")
        if not 0.0 <= minimum_valid_fraction <= 1.0:
            raise ValueError("minimum_valid_fraction must be between 0 and 1.")

        x, y = self.transform(lon, lat)
        summit = self.sample_xy(x, y)
        if not summit.in_extent or summit.elevation is None:
            return summit, tuple(
                LocalReliefMeasurement(ring, None, None, None, None, 0.0) for ring in rings
            )

        max_radius_m = max(ring.outer_radius_m for ring in rings)
        window = self._window_for_radius(lat, lon, x, y, max_radius_m)
        if window.width <= 0 or window.height <= 0:
            return summit, tuple(
                LocalReliefMeasurement(ring, None, None, None, None, 0.0) for ring in rings
            )

        dem = self.dataset
        values = dem.read(
            1,
            window=window,
            masked=True,
            boundless=True,
        )
        distances_m = self._cell_center_distances_m(window, lat, lon, x, y)
        value_mask = np.ma.getmaskarray(values)
        finite_mask = np.isfinite(np.asarray(values.data, dtype=float))
        valid_data_mask = ~value_mask & finite_mask

        measurements: list[LocalReliefMeasurement] = []
        for ring in rings:
            annulus_mask = (
                (distances_m >= ring.inner_radius_m)
                & (distances_m <= ring.outer_radius_m)
            )
            annulus_cell_count = int(np.count_nonzero(annulus_mask))
            valid_mask = annulus_mask & valid_data_mask
            valid_cell_count = int(np.count_nonzero(valid_mask))
            valid_fraction = (
                valid_cell_count / annulus_cell_count if annulus_cell_count else 0.0
            )

            if (
                annulus_cell_count == 0
                or valid_cell_count == 0
                or valid_fraction < minimum_valid_fraction
            ):
                measurements.append(
                    LocalReliefMeasurement(ring, None, None, None, None, valid_fraction)
                )
                continue

            valid_values = np.asarray(values.data, dtype=float)[valid_mask]
            median_elevation = float(np.median(valid_values))
            p25_elevation = float(np.percentile(valid_values, 25.0))
            median_relief_m = summit.elevation - median_elevation
            p25_relief_m = summit.elevation - p25_elevation
            measurements.append(
                LocalReliefMeasurement(
                    ring=ring,
                    median_elevation=median_elevation,
                    p25_elevation=p25_elevation,
                    median_relief_m=median_relief_m,
                    p25_relief_m=p25_relief_m,
                    valid_fraction=valid_fraction,
                )
            )

        return summit, tuple(measurements)

    def _window_for_radius(
        self,
        lat: float,
        lon: float,
        x: float,
        y: float,
        radius_m: float,
    ) -> Window:
        """Return the full raster window covering a radius around a point.

        The window is intentionally not clipped to the DEM extent. Local-relief
        reads use Rasterio boundless mode so cells outside the DEM remain masked
        and count against the requested annulus coverage. This prevents features
        near DEM edges from appearing to have complete terrain coverage when only
        part of the annulus is available.
        """
        dem = self.dataset

        if dem.crs is not None and dem.crs.is_projected:
            unit_to_m = _projected_unit_to_meters(dem)
            radius_units = radius_m / unit_to_m
            bounds = (
                x - radius_units,
                y - radius_units,
                x + radius_units,
                y + radius_units,
            )
        else:
            west_lon, _, _ = WGS84_GEOD.fwd(lon, lat, 270.0, radius_m)
            east_lon, _, _ = WGS84_GEOD.fwd(lon, lat, 90.0, radius_m)
            _, south_lat, _ = WGS84_GEOD.fwd(lon, lat, 180.0, radius_m)
            _, north_lat, _ = WGS84_GEOD.fwd(lon, lat, 0.0, radius_m)
            west_x, south_y = self.transform(west_lon, south_lat)
            east_x, north_y = self.transform(east_lon, north_lat)
            bounds = (
                min(west_x, east_x),
                min(south_y, north_y),
                max(west_x, east_x),
                max(south_y, north_y),
            )

        raw_window = from_bounds(*bounds, transform=dem.transform)
        return raw_window.round_offsets().round_lengths()

    def _cell_center_distances_m(
        self,
        window: Window,
        lat: float,
        lon: float,
        x: float,
        y: float,
    ) -> np.ndarray:
        """Return feature-to-cell-center distances for a raster window in meters."""
        dem = self.dataset
        rows = np.arange(int(window.height))
        cols = np.arange(int(window.width))
        col_grid, row_grid = np.meshgrid(cols, rows)
        transform = dem.window_transform(window)

        center_x = (
            transform.c
            + (col_grid + 0.5) * transform.a
            + (row_grid + 0.5) * transform.b
        )
        center_y = (
            transform.f
            + (col_grid + 0.5) * transform.d
            + (row_grid + 0.5) * transform.e
        )

        if dem.crs is not None and dem.crs.is_projected:
            unit_to_m = _projected_unit_to_meters(dem)
            return np.hypot(center_x - x, center_y - y) * unit_to_m

        if self._to_wgs84 is None:
            raise RuntimeError("DEM is not open. Use DemRaster as a context manager.")

        cell_lon, cell_lat = self._to_wgs84.transform(center_x, center_y)
        origin_lon = np.full(center_x.shape, lon, dtype=float)
        origin_lat = np.full(center_y.shape, lat, dtype=float)
        _, _, distance_m = WGS84_GEOD.inv(
            origin_lon,
            origin_lat,
            cell_lon,
            cell_lat,
        )
        return np.asarray(distance_m, dtype=float)


def _projected_unit_to_meters(dem: DatasetReader) -> float:
    """Return meters represented by one projected CRS unit.

    Args:
        dem: Open projected Rasterio dataset.

    Returns:
        Linear conversion factor from CRS units to meters.

    Raises:
        ValueError: If the projected CRS does not expose a usable linear unit.
    """
    crs = dem.crs
    if crs is None or not crs.is_projected:
        raise ValueError("DEM CRS is not projected.")

    try:
        _, factor = crs.linear_units_factor
    except (AttributeError, TypeError, ValueError) as exc:
        raise ValueError(f"Cannot determine linear units for DEM CRS: {crs}") from exc

    factor = float(factor)
    if factor <= 0:
        raise ValueError(f"Invalid linear-unit conversion for DEM CRS: {crs}")
    return factor


def _format_radius(radius_m: float) -> str:
    """Format a radius for a stable CSV column name."""
    return str(int(radius_m)) if radius_m.is_integer() else str(radius_m).replace(".", "p")


def count_csv_rows(csv_path: Path) -> int:
    """Return the number of data rows in a CSV, excluding the header."""
    with Path(csv_path).open("r", newline="", encoding="utf-8-sig") as handle:
        return max(sum(1 for _ in handle) - 1, 0)


def iter_rows(
    reader: csv.DictReader,
    limit: int | None,
) -> Iterator[dict[str, str]]:
    """Yield CSV rows, stopping after ``limit`` rows when specified."""
    for index, row in enumerate(reader):
        if limit is not None and index >= limit:
            return
        yield row


def parse_coordinate(
    row: dict[str, str],
    column: str,
    row_number: int,
) -> float:
    """Parse one coordinate value."""
    raw_value = row.get(column)
    if raw_value is None:
        raise ValueError(f"CSV is missing required column '{column}'.")

    try:
        return float(raw_value)
    except (TypeError, ValueError) as exc:
        raise ValueError(
            f"Invalid {column!r} value on CSV row {row_number}: {raw_value!r}"
        ) from exc


def parse_elevation(
    row: dict[str, str],
    column: str,
    row_number: int,
) -> float | None:
    """Parse an optional elevation, treating an empty value as missing."""
    raw_value = row.get(column)
    if raw_value is None:
        raise ValueError(f"CSV is missing required column '{column}'.")

    raw_value = raw_value.strip()
    if not raw_value:
        return None

    try:
        return float(raw_value)
    except ValueError as exc:
        raise ValueError(
            f"Invalid {column!r} value on CSV row {row_number}: {raw_value!r}"
        ) from exc


def require_columns(fieldnames: list[str], required_columns: tuple[str, ...]) -> None:
    """Validate that a CSV contains all required columns."""
    missing = [name for name in required_columns if name not in fieldnames]
    if missing:
        raise ValueError(f"CSV is missing required column(s): {', '.join(missing)}")


def format_elevation(elevation: float) -> str:
    """Format a DEM-derived elevation in whole meters."""
    return str(round(elevation))


