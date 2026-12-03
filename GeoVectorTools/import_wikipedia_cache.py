#!/usr/bin/env python3
"""One-time, offline migration of the schema-v2 Wikipedia JSON cache to SQLite.

The JSON source is never modified. The requested destination must not exist.
The database is published only after exhaustive round-trip and index verification.
This is a migration tool, NOT a JSON compatibility layer for runtime consumers.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sqlite3
import sys
import tempfile
import time

SOURCE_SCHEMA_VERSION = 2
DATABASE_FORMAT_VERSION = 1
BATCH_SIZE = 1000

SCHEMA = """
PRAGMA foreign_keys = ON;
CREATE TABLE cache_meta (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);
CREATE TABLE wikipedia (
    cache_key TEXT PRIMARY KEY COLLATE BINARY,
    payload_json TEXT NOT NULL,
    wikidata_id TEXT
);
CREATE INDEX wikipedia_wikidata_id_idx
    ON wikipedia(wikidata_id) WHERE wikidata_id IS NOT NULL;
CREATE TABLE wikidata (
    qid TEXT PRIMARY KEY COLLATE BINARY,
    payload_json TEXT NOT NULL
);
CREATE TABLE wikidata_instance_of (
    entity_qid TEXT NOT NULL,
    class_qid TEXT NOT NULL,
    PRIMARY KEY (entity_qid, class_qid),
    FOREIGN KEY (entity_qid) REFERENCES wikidata(qid) ON DELETE CASCADE
);
CREATE INDEX wikidata_instance_of_class_idx
    ON wikidata_instance_of(class_qid);
"""


def _qid(value: object, location: str) -> str:
    if not isinstance(value, str) or not value.startswith('Q') or not value[1:].isdigit():
        raise ValueError(f'{location}: invalid Wikidata QID {value!r}')
    return value


def _validate_source(source: Path) -> dict:
    if not source.is_file():
        raise ValueError(f'Wikipedia JSON source does not exist or is not a file: {source}')
    try:
        with source.open('r', encoding='utf-8') as stream:
            data = json.load(stream)
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ValueError(f'Cannot read Wikipedia JSON source {source}: {exc}') from exc
    if not isinstance(data, dict) or data.get('schema_version') != SOURCE_SCHEMA_VERSION:
        raise ValueError(f'Wikipedia JSON source {source} must have schema_version=2')
    if set(data) != {'schema_version', 'wikipedia', 'wikidata'}:
        raise ValueError(f'Wikipedia JSON source {source} must contain exactly schema_version, wikipedia, wikidata')
    if not isinstance(data['wikipedia'], dict) or not isinstance(data['wikidata'], dict):
        raise ValueError('Wikipedia JSON source wikipedia and wikidata sections must be objects')
    return data


class _Progress:
    def __init__(self):
        self.last = time.monotonic()

    def update(self, phase: str, n: int, total: int, *, force: bool = False):
        now = time.monotonic()
        if force or now - self.last >= 2.0:
            # This is transient progress: not a permanent newline-delimited console record.
            print(f'{phase}: {n:,}/{total:,} ({n / total:.1%})' if total else
                  f'{phase}: 0/0 (100.0%)', end='\r', file=sys.stderr, flush=True)
            self.last = now


def _insert_entries(db: sqlite3.Connection, table: str, entries: dict, progress: _Progress):
    total = len(entries)
    batch = []
    completed = 0
    statement = ('INSERT INTO wikipedia(cache_key,payload_json,wikidata_id) VALUES(?,?,?)'
                 if table == 'wikipedia' else
                 'INSERT INTO wikidata(qid,payload_json) VALUES(?,?)')
    for key, entry in entries.items():
        if not isinstance(key, str) or not key:
            raise ValueError(f'{table} contains a nonempty-string key violation: {key!r}')
        if table == 'wikidata':
            _qid(key, f'wikidata[{key!r}]')
        if not isinstance(entry, dict):
            raise ValueError(f'{table}[{key!r}] must be an object')
        payload = json.dumps(entry, ensure_ascii=False, allow_nan=False, separators=(',', ':'))
        if table == 'wikipedia':
            referenced = entry.get('wikidata_id')
            if referenced is not None:
                _qid(referenced, f'wikipedia[{key!r}].wikidata_id')
            batch.append((key, payload, referenced))
        else:
            batch.append((key, payload))
        if len(batch) >= BATCH_SIZE:
            with db:
                db.executemany(statement, batch)
                if table == 'wikidata':
                    _insert_classes(db, batch)
            completed += len(batch)
            batch.clear()
            progress.update(f'Import {table}', completed, total)
    if batch:
        with db:
            db.executemany(statement, batch)
            if table == 'wikidata':
                _insert_classes(db, batch)
        completed += len(batch)
    progress.update(f'Import {table}', completed, total, force=True)


def _insert_classes(db: sqlite3.Connection, batch: list[tuple[str, str]]):
    rows = []
    for entity_qid, payload in batch:
        entry = json.loads(payload)
        if 'instance_of' not in entry or not isinstance(entry['instance_of'], list):
            raise ValueError(f'wikidata[{entity_qid!r}].instance_of must be a list')
        # Projection is a set; payload retains any duplicates and original ordering.
        for class_qid in set(entry['instance_of']):
            rows.append((entity_qid, _qid(class_qid, f'wikidata[{entity_qid!r}].instance_of')))
    db.executemany('INSERT INTO wikidata_instance_of(entity_qid,class_qid) VALUES(?,?)', rows)


def _verify(db: sqlite3.Connection, data: dict, progress: _Progress):
    for table in ('wikipedia', 'wikidata'):
        entries = data[table]
        count = db.execute(f'SELECT COUNT(*) FROM {table}').fetchone()[0]
        if count != len(entries):
            raise ValueError(f'{table} count mismatch: SQLite={count}, JSON={len(entries)}')
        key_column = 'cache_key' if table == 'wikipedia' else 'qid'
        completed = 0
        # Compare keyed entries, including fields present vs absent; never normalize keys.
        for key, payload, *projection in db.execute(
                f'SELECT {key_column},payload_json' +
                (',wikidata_id' if table == 'wikipedia' else '') + f' FROM {table}'):
            if key not in entries:
                raise ValueError(f'{table} unexpected key: {key!r}')
            original = entries[key]
            if json.loads(payload) != original:
                raise ValueError(f'{table}[{key!r}] changed during migration')
            if table == 'wikipedia' and projection[0] != original.get('wikidata_id'):
                raise ValueError(f'wikipedia[{key!r}] wikidata_id projection mismatch')
            completed += 1
            progress.update(f'Verify {table}', completed, count)
        if completed != len(entries):
            raise ValueError(f'{table}: verified only {completed}/{len(entries)} records')
        progress.update(f'Verify {table}', completed, count, force=True)

    expected_linked = {e['wikidata_id'] for e in data['wikipedia'].values()
                       if e.get('wikidata_id')}
    actual_linked = {qid for (qid,) in db.execute(
        'SELECT DISTINCT wikidata_id FROM wikipedia WHERE wikidata_id IS NOT NULL')}
    if actual_linked != expected_linked:
        raise ValueError('Wikipedia-linked Wikidata QID set mismatch')

    expected_classes = {qid for entry in data['wikidata'].values()
                        for qid in entry['instance_of']}
    actual_classes = {qid for (qid,) in db.execute(
        'SELECT DISTINCT class_qid FROM wikidata_instance_of')}
    if actual_classes != expected_classes:
        raise ValueError('Wikidata instance_of QID set mismatch')
    expected_pairs = {(entity, cls) for entity, entry in data['wikidata'].items()
                      for cls in entry['instance_of']}
    actual_pairs = set(db.execute('SELECT entity_qid,class_qid FROM wikidata_instance_of'))
    if actual_pairs != expected_pairs:
        raise ValueError('Wikidata instance_of entity/class projection mismatch')
    if db.execute('PRAGMA integrity_check').fetchone()[0] != 'ok':
        raise ValueError('SQLite integrity_check failed')
    fk_errors = db.execute('PRAGMA foreign_key_check').fetchall()
    if fk_errors:
        raise ValueError(f'SQLite foreign_key_check failed: {fk_errors[:5]}')


def import_cache(source: Path, destination: Path) -> dict[str, int | float]:
    source = source.resolve(strict=False)
    destination = destination.absolute()
    if source == destination:
        raise ValueError('JSON source and SQLite destination cannot be the same path')
    if destination.exists() or destination.is_symlink():
        raise FileExistsError(f'Refusing to overwrite existing database: {destination}')
    if not destination.parent.is_dir():
        raise ValueError(f'Destination directory does not exist: {destination.parent}. '
                         'Create the protected data/databases directory explicitly.')
    started = time.monotonic()
    data = _validate_source(source)
    progress = _Progress()
    fd, staged_name = tempfile.mkstemp(prefix=f'.{destination.name}.import-',
                                       suffix='.sqlite', dir=destination.parent)
    os.close(fd)
    staged = Path(staged_name)
    published = False
    try:
        db = sqlite3.connect(staged)
        try:
            db.execute('PRAGMA foreign_keys=ON')
            db.executescript(SCHEMA)
            with db:
                db.executemany('INSERT INTO cache_meta(key,value) VALUES(?,?)', [
                    ('database_format_version', str(DATABASE_FORMAT_VERSION)),
                    ('source_schema_version', str(SOURCE_SCHEMA_VERSION)),
                    ('import_complete', '0')])
            _insert_entries(db, 'wikipedia', data['wikipedia'], progress)
            _insert_entries(db, 'wikidata', data['wikidata'], progress)
            _verify(db, data, progress)
            with db:
                db.execute("UPDATE cache_meta SET value='1' WHERE key='import_complete'")
        finally:
            db.close()
        # Reopen read-only, verifying the durable SQLite file and completed state.
        reader = sqlite3.connect(staged.as_uri() + '?mode=ro', uri=True)
        try:
            meta = dict(reader.execute('SELECT key,value FROM cache_meta'))
            if meta != {'database_format_version': str(DATABASE_FORMAT_VERSION),
                        'source_schema_version': str(SOURCE_SCHEMA_VERSION),
                        'import_complete': '1'}:
                raise ValueError(f'Imported database has incomplete metadata: {meta!r}')
            if reader.execute('PRAGMA integrity_check').fetchone()[0] != 'ok':
                raise ValueError('Published SQLite database failed integrity_check')
        finally:
            reader.close()
        # Atomic no-overwrite publication on the same filesystem. Never clobber a
        # database created between the preflight check and publication.
        os.link(staged, destination)
        published = True
        elapsed = time.monotonic() - started
        return {'wikipedia': len(data['wikipedia']), 'wikidata': len(data['wikidata']),
                'bytes': destination.stat().st_size, 'seconds': round(elapsed, 2)}
    finally:
        staged.unlink(missing_ok=True)
        if not published:
            # No destination was touched on errors.
            pass


def add_cli_arguments(parser: argparse.ArgumentParser) -> None:
    """Register operation-specific command-line arguments."""
    parser.add_argument('--input', type=Path, required=True, help='Existing schema-v2 JSON cache')
    parser.add_argument('--output', type=Path, required=True, help='New SQLite cache; must not exist')


def execute_cli(args: argparse.Namespace) -> int | None:
    """Execute the operation with parsed arguments and return its original status."""
    try:
        stats = import_cache(args.input, args.output)
    except (ValueError, FileExistsError, OSError, sqlite3.Error, TypeError) as exc:
        print(f'ERROR: Wikipedia cache import failed: {exc}', file=sys.stderr)
        return 1
    print(f"Import complete: {stats['wikipedia']:,} Wikipedia, "
          f"{stats['wikidata']:,} Wikidata entries; "
          f"{stats['bytes']:,} bytes; {stats['seconds']:.2f}s. "
          f"Source JSON unchanged; SQLite verified: {args.output}")
    return 0
