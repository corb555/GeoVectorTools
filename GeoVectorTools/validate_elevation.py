"""Validate PostGIS OSM peak elevations against a DEM, with resumable batch commits.

The OSM peaks view reads tags -> 'ele', so corrections update that hstore key.
The first observed original is retained in planet_osm_point.osm_ele (if NULL).
Run after OSM import and before publication/extraction.
"""
from __future__ import annotations

import argparse
import csv
import logging
import math
import os
from pathlib import Path
import re
import sqlite3
import sys
import tempfile
import time

LOGGER = logging.getLogger("ValidateElevation")
PROGRESS_INTERVAL_SECONDS = 1.0
_RELATION = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*\.[A-Za-z_][A-Za-z0-9_]*$")


class ValidationError(ValueError):
    pass


def _report_progress(message: str) -> None:
    """Emit a flushed, carriage-return-terminated progress update.

    Args:
        message: Current validation status for the calling console.
    """
    print(message, end="\r", file=sys.stdout, flush=True)


def parse_elevation(raw):
    """Parse OSM elevations into meters, including values explicitly marked ft."""
    if raw is None or str(raw).strip() == "":
        return None
    text = str(raw).strip()
    # Bare numbers and m are meters; ft is converted to meters.
    # Other unit annotations remain invalid rather than being guessed.
    match = re.fullmatch(r"([+-]?(?:\d+(?:\.\d*)?|\.\d+))\s*(m|ft)?", text, re.I)
    if not match:
        return None
    result = float(match.group(1))
    if match.group(2) and match.group(2).lower() == "ft":
        result *= 0.3048
    return result if math.isfinite(result) else None


def decide(original, dem, threshold=1000):
    """Return (replacement or None, reason). A None replacement means no write."""
    if dem is None or not math.isfinite(dem):
        return None, "dem_nodata"
    if original is None:
        return dem, "missing_osm"
    if original == 0 and dem > 10:
        return dem, "zero_osm"
    if abs(original - dem) > threshold:
        return dem, "large_difference"
    return None, "retained"


def _quote_relation(relation):
    if not _RELATION.fullmatch(relation):
        raise ValidationError(f"Invalid schema-qualified PostGIS table: {relation!r}")
    return '.'.join('"' + part + '"' for part in relation.split('.'))


def _temporary_file(path: Path):
    if not path.parent.is_dir():
        raise ValidationError(f"Output directory does not exist: {path.parent}")
    fd, name = tempfile.mkstemp(prefix=path.name + '.', suffix='.tmp', dir=path.parent)
    return fd, Path(name)



class ElevationCache:
    """Cache DEM observations by DEM version and exact WGS84 coordinates.

    DEM identity uses filename, byte size, and nanosecond modification time.
    NULL sample values deliberately cache NoData observations.
    """

    def __init__(self, cache_file: Path, dem_path: Path, dataset):
        cache_file = Path(cache_file)
        if not cache_file.parent.is_dir():
            raise ValidationError(f"Cache directory does not exist: {cache_file.parent}")
        stat = Path(dem_path).stat()
        self.connection = sqlite3.connect(cache_file)
        self.hits = 0
        self.misses = 0
        self.dem_id = None
        try:
            self.connection.execute("PRAGMA foreign_keys = ON")
            self.connection.executescript("""
                CREATE TABLE IF NOT EXISTS dem_sources (
                    dem_id INTEGER PRIMARY KEY,
                    filename TEXT NOT NULL,
                    file_size INTEGER NOT NULL,
                    modified_ns INTEGER NOT NULL,
                    crs TEXT NOT NULL,
                    width INTEGER NOT NULL,
                    height INTEGER NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(filename, file_size, modified_ns)
                );
                CREATE TABLE IF NOT EXISTS elevation_samples (
                    dem_id INTEGER NOT NULL REFERENCES dem_sources(dem_id),
                    lat REAL NOT NULL,
                    lon REAL NOT NULL,
                    elevation REAL,
                    PRIMARY KEY (dem_id, lat, lon)
                );
            """)
            self.connection.execute("""
                INSERT OR IGNORE INTO dem_sources
                    (filename, file_size, modified_ns, crs, width, height)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (Path(dem_path).name, stat.st_size, stat.st_mtime_ns,
                  str(dataset.crs), dataset.width, dataset.height))
            row = self.connection.execute("""
                SELECT dem_id, crs, width, height FROM dem_sources
                WHERE filename=? AND file_size=? AND modified_ns=?
            """, (Path(dem_path).name, stat.st_size, stat.st_mtime_ns)).fetchone()
            if row[1:] != (str(dataset.crs), dataset.width, dataset.height):
                raise ValidationError(
                    f"DEM identity collision for {Path(dem_path).name!r}: "
                    "same name/size/mtime but different raster metadata"
                )
            self.dem_id = row[0]
            self.connection.commit()
        except Exception:
            self.connection.close()
            raise

    def lookup_batch(self, locations):
        """Return index-to-elevation hits and index-to-location cache misses.

        Locations are (lat, lon), or None if outside coverage. All returned
        hits include explicit NoData (None) observations.
        """
        keys = {location for location in locations if location is not None}
        found = {}
        # SQLite parameter limit is conservatively respected by chunking.
        keys = list(keys)
        for offset in range(0, len(keys), 400):
            chunk = keys[offset:offset + 400]
            conditions = " OR ".join("(lat=? AND lon=?)" for _ in chunk)
            params = [self.dem_id]
            for lat, lon in chunk:
                params.extend((lat, lon))
            for lat, lon, value in self.connection.execute(
                "SELECT lat, lon, elevation FROM elevation_samples "
                f"WHERE dem_id=? AND ({conditions})", params
            ):
                found[(lat, lon)] = value
        hits = {}
        misses = {}
        for index, location in enumerate(locations):
            if location is None:
                continue
            if location in found:
                hits[index] = found[location]
                self.hits += 1
            else:
                misses[index] = location
                self.misses += 1
        return hits, misses

    def save_batch(self, samples):
        """Persist (lat, lon, elevation) observations after a completed batch."""
        self.connection.executemany("""
            INSERT INTO elevation_samples (dem_id, lat, lon, elevation)
            VALUES (?, ?, ?, ?)
            ON CONFLICT (dem_id, lat, lon)
            DO UPDATE SET elevation=excluded.elevation
        """, ((self.dem_id, lat, lon, elev) for lat, lon, elev in samples))
        self.connection.commit()

    def close(self):
        self.connection.close()

def run(connection, dem_path, marker, *, table,
        diagnostics=None, batch_size=1000, threshold=1000, classes=None,
        cache_file=None):
    import rasterio
    from pyproj import Transformer
    from rasterio.warp import transform_bounds

    if batch_size < 1:
        raise ValidationError("--batch-size must be positive")
    if threshold <= 0:
        raise ValidationError("--threshold must be positive")
    classes =  tuple(classes)
    if not classes or any(not isinstance(value, str) or not value.strip() for value in classes):
        raise ValidationError("At least one nonempty --class value is required")
    classes = tuple(dict.fromkeys(classes))
    table_sql = _quote_relation(table)
    marker = Path(marker)
    if not marker.parent.is_dir():
        raise ValidationError(f"Marker directory does not exist: {marker.parent}")
    diagnostics = Path(diagnostics) if diagnostics else None
    if diagnostics and not diagnostics.parent.is_dir():
        raise ValidationError(f"Diagnostics directory does not exist: {diagnostics.parent}")
    # An old marker must not indicate success after partial commits and failure.
    marker.unlink(missing_ok=True)
    tmp = None
    fp = None
    cache = None
    processed = changed = missing_dem = 0
    try:
        _report_progress("Opening DEM and preparing elevation validation...")
        with rasterio.open(dem_path) as ds:
            if ds.crs is None:
                raise ValidationError(f"DEM has no CRS: {dem_path}")
            if cache_file is not None:
                cache = ElevationCache(Path(cache_file), Path(dem_path), ds)
                LOGGER.info("DEM cache: %s (DEM ID %s)", cache_file, cache.dem_id)
            transformer = Transformer.from_crs('EPSG:4326', ds.crs, always_xy=True)
            # Transform the DEM bounds to WGS84 for a PostGIS indexable extent
            # predicate. Densification handles curved projected-raster edges.
            west, south, east, north = transform_bounds(
                ds.crs, 'EPSG:4326', *ds.bounds, densify_pts=21)
            if not all(map(math.isfinite, (west, south, east, north))):
                raise ValidationError(f'Invalid geographic DEM bounds: {dem_path}')
            with connection.cursor() as cur:
                cur.execute(f'SELECT ST_SRID(way) FROM {table_sql} WHERE way IS NOT NULL LIMIT 1')
                result = cur.fetchone()
                if result is None or not result[0]:
                    raise ValidationError(f'Cannot determine geometry SRID in {table}')
                geometry_srid = result[0]
            LOGGER.debug('Limiting %s to DEM bounds (WGS84): %.6f,%.6f,%.6f,%.6f',
                        table, west, south, east, north)
            with connection.cursor() as cur:
                cur.execute(f'ALTER TABLE {table_sql} ADD COLUMN IF NOT EXISTS osm_ele text')
            connection.commit()
            if diagnostics:
                fd, tmp = _temporary_file(diagnostics)
                fp = os.fdopen(fd, 'w', newline='', encoding='utf-8')
                writer = csv.writer(fp)
                writer.writerow(['osm_id', 'name', 'osm_ele', 'previous_ele', 'dem_ele', 'new_ele', 'reason'])
            else:
                writer = None
            last_id = None
            batch_number = 0
            while True:
                _report_progress(
                    f"Validated {processed:,}; corrected {changed:,}; "
                    f"without DEM {missing_dem:,} | Fetching batch {batch_number + 1:,}..."
                )
                with connection.cursor() as cur:
                    # Keyset pagination survives commits between batches.
                    cur.execute(f'''SELECT osm_id, name, tags -> 'ele', osm_ele,
                                ST_X(ST_Transform(way,4326)), ST_Y(ST_Transform(way,4326))
                            FROM {table_sql}
                            WHERE class = ANY(%s)
                              AND ST_Intersects(
                                  way,
                                  ST_Transform(
                                      ST_MakeEnvelope(%s, %s, %s, %s, 4326), %s))
                              AND (%s::bigint IS NULL OR osm_id > %s::bigint)
                            ORDER BY osm_id LIMIT %s''',
                            (list(classes), west, south, east, north, geometry_srid,
                             last_id, last_id, batch_size))
                    batch = cur.fetchall()
                if not batch:
                    break
                batch_number += 1
                _report_progress(
                    f"Validated {processed:,} | Batch {batch_number:,}: "
                    f"Preparing {len(batch):,} features..."
                )
                coords = [transformer.transform(lon, lat) if lon is not None and lat is not None else (float('nan'),float('nan'))
                          for _, _, _, _, lon, lat in batch]
                inside = []
                for x, y in coords:
                    try:
                        row, col = ds.index(x, y)
                        inside.append(math.isfinite(x) and math.isfinite(y) and
                                      0 <= row < ds.height and 0 <= col < ds.width)
                    except (ValueError, OverflowError):
                        inside.append(False)
                indexes = [i for i, ok in enumerate(inside) if ok]
                # Fetch cached DEM observations by exact WGS84 lat/lon.
                # A cached NULL is a genuine NoData hit, not a missing entry.
                locations = [None] * len(batch)
                for i in indexes:
                    lat, lon = batch[i][5], batch[i][4]
                    if lat is not None and lon is not None:
                        locations[i] = (lat, lon)
                if cache is not None:
                    _report_progress(
                        f"Validated {processed:,} | Batch {batch_number:,}: Checking DEM cache..."
                    )
                    sampled, misses = cache.lookup_batch(locations)
                    sample_indexes = list(misses)
                else:
                    sampled = {}
                    sample_indexes = indexes
                new_samples = []
                if sample_indexes:
                    sample_count = len(sample_indexes)
                    sample_status = (
                        f"Validated {processed:,} | Batch {batch_number:,}: Sampling DEM"
                    )
                    _report_progress(f"{sample_status} 0/{sample_count:,}")
                    next_report = time.monotonic() + PROGRESS_INTERVAL_SECONDS
                    for completed, (i, value) in enumerate(
                        zip(sample_indexes, ds.sample(
                            (coords[i] for i in sample_indexes), masked=True)),
                        start=1,
                    ):
                        dem_value = None
                        sample_value = value[0]
                        if not hasattr(sample_value, 'mask') or not bool(sample_value.mask):
                            candidate = float(sample_value)
                            if math.isfinite(candidate) and (ds.nodata is None or candidate != ds.nodata):
                                dem_value = candidate
                        sampled[i] = dem_value
                        if cache is not None and locations[i] is not None:
                            lat, lon = locations[i]
                            new_samples.append((lat, lon, dem_value))
                        now = time.monotonic()
                        if now >= next_report or completed == sample_count:
                            _report_progress(
                                f"{sample_status} {completed:,}/{sample_count:,}"
                            )
                            next_report = now + PROGRESS_INTERVAL_SECONDS
                _report_progress(
                    f"Validated {processed:,} | Batch {batch_number:,}: Validating elevations..."
                )
                updates = []
                for i, (osm_id, name, raw, saved_original, lon, lat) in enumerate(batch):
                    original_raw = raw
                    original = parse_elevation(raw)
                    previous = parse_elevation(raw)
                    dem = sampled.get(i)
                    if dem is None:
                        missing_dem += 1
                    replacement, reason = decide(original, dem, threshold)
                    # First captured OSM value is a convenience, not an import-history tracker.
                    # Always validate the current ele value, including after monthly imports.
                    save_original = saved_original is None and raw is not None
                    corrected = replacement is not None and (previous is None or abs(previous - replacement) > 1e-6)
                    if save_original or corrected:
                        new_ele = format(replacement, '.2f').rstrip('0').rstrip('.') if corrected else None
                        updates.append((new_ele, raw if save_original else None, osm_id))
                        if corrected:
                            changed += 1
                    if writer is not None and (corrected or save_original or reason != 'retained'):
                        writer.writerow([osm_id, name, original_raw or '', raw or '',
                                         '' if dem is None else round(dem, 3),
                                         new_ele if corrected else raw or '', reason])
                    processed += 1
                _report_progress(
                    f"Validated {processed:,}; corrected {changed:,}; "
                    f"without DEM {missing_dem:,} | Writing {len(updates):,} rows..."
                )
                with connection.cursor() as cur:
                    cur.executemany(f'''UPDATE {table_sql}
                        SET tags = CASE WHEN %s::text IS NULL THEN tags
                                        ELSE COALESCE(tags, ''::hstore) || hstore('ele', %s::text) END,
                            osm_ele = COALESCE(osm_ele, %s::text)
                        WHERE osm_id = %s''',
                        [(e, e, original, oid) for e, original, oid in updates])
                connection.commit()
                if cache is not None:
                    _report_progress(
                        f"Validated {processed:,} | Batch {batch_number:,}: Saving DEM cache..."
                    )
                    cache.save_batch(new_samples)
                last_id = batch[-1][0]
                _report_progress(
                    f"Validated {processed:,}; corrected {changed:,}; "
                    f"without DEM {missing_dem:,}"
                )
            _report_progress(
                f"Validated {processed:,}; corrected {changed:,}; "
                f"without DEM {missing_dem:,} | Finalizing outputs..."
            )
            if fp:
                fp.flush()
                os.fsync(fp.fileno())
                fp.close()
                fp = None
                os.replace(tmp, diagnostics)
                tmp = None
            fd, pending_marker = _temporary_file(marker)
            try:
                with os.fdopen(fd, 'w', encoding='utf-8') as out:
                    out.write(f'validated={processed}\ncorrected={changed}\nno_dem={missing_dem}\ndem={dem_path}\n')
                    out.flush()
                    os.fsync(out.fileno())
                os.replace(pending_marker, marker)
            finally:
                pending_marker.unlink(missing_ok=True)
            if cache is not None:
                LOGGER.info('DEM cache: hits=%s misses=%s', cache.hits, cache.misses)
            LOGGER.info('Complete: validated=%s corrected=%s no_dem=%s marker=%s', processed, changed, missing_dem, marker)
            return processed, changed
    except Exception:
        connection.rollback()
        raise
    finally:
        if cache is not None:
            cache.close()
        if fp:
            fp.close()
        if tmp:
            tmp.unlink(missing_ok=True)


def add_cli_arguments(p: argparse.ArgumentParser) -> None:
    """Register operation-specific command-line arguments."""
    connection_group = p.add_mutually_exclusive_group(required=True)
    connection_group.add_argument('--db-service', help='libpq service name')
    connection_group.add_argument('--database', help='libpq connection string (legacy)')
    p.add_argument('--dem', required=True, type=Path, help='DEM raster file')
    p.add_argument('--cache-file', required=True, type=Path, help='Persistent SQLite DEM sample cache')
    p.add_argument('--marker-file', required=True, type=Path, help='Tool-owned LiteBuild primary output')
    p.add_argument('--diagnostics', type=Path, help='Optional diagnostic CSV')
    p.add_argument('--table', required=True)
    p.add_argument('--batch-size', type=int, default=1000)
    p.add_argument('--threshold', type=float, default=1000)
    p.add_argument('--class', dest='classes', action='append', default=None,
                   help="Filter by PostGIS class; repeat for multiple classes ")


def execute_cli(args: argparse.Namespace) -> int | None:
    """Execute the operation with parsed arguments and return its original status."""
    logging.basicConfig(level=logging.DEBUG if args.verbose else logging.INFO,
                        format='%(levelname)s: %(message)s')
    try:
        import psycopg
        import rasterio  # noqa: F401
        import pyproj  # noqa: F401
        if not args.dem.is_file():
            raise ValidationError(f'DEM not found: {args.dem}')
        with psycopg.connect(f"service={args.db_service}" if args.db_service else args.database) as conn:
            run(conn, args.dem, args.marker_file, table=args.table,
                diagnostics=args.diagnostics, batch_size=args.batch_size,
                threshold=args.threshold, classes=args.classes, cache_file=args.cache_file)
        return 0
    except Exception as exc:
        LOGGER.error('ValidateElevation failed: %s', exc)
        return 1
