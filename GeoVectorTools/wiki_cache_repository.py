"""SQLite persistence for the existing schema-v2 Wikipedia/Wikidata cache.

No Wikimedia interpretation, lookup-key normalization or matching policy lives here.
The caller supplies existing cache keys and original entry mappings.  Database
opening never initializes or upgrades a cache.  JSON migration is a separate tool.
"""
from __future__ import annotations

import json
from pathlib import Path
import sqlite3
from typing import Iterable

DATABASE_FORMAT_VERSION = '1'
SOURCE_SCHEMA_VERSION = '2'
MAX_SQL_PARAMETERS = 500


class WikiCacheRepository:
    def __init__(self, connection: sqlite3.Connection, path: Path, readonly: bool):
        self._db = connection
        self.path = path
        self.readonly = readonly
        self._closed = False

    @classmethod
    def open_existing(cls, path: str | Path, *, readonly: bool = True) -> 'WikiCacheRepository':
        path = Path(path).expanduser().resolve()
        if not path.is_file():
            raise FileNotFoundError(f'Wikipedia SQLite cache does not exist: {path}. '
                                    'Migrate the protected JSON cache first; do not initialize a blank cache.')
        # mode=rw explicitly prevents the usual sqlite3.connect() implicit creation.
        mode = 'ro' if readonly else 'rw'
        try:
            db = sqlite3.connect(f'{path.as_uri()}?mode={mode}', uri=True, timeout=5.0)
        except sqlite3.Error as exc:
            raise ValueError(f'Cannot open Wikipedia SQLite cache {path} ({mode}): {exc}') from exc
        try:
            db.execute('PRAGMA busy_timeout=5000')
            db.execute('PRAGMA foreign_keys=ON')
            cls._validate_schema(db, path)
            return cls(db, path, readonly)
        except Exception:
            db.close()
            raise

    @staticmethod
    def _validate_schema(db: sqlite3.Connection, path: Path) -> None:
        try:
            meta = dict(db.execute('SELECT key,value FROM cache_meta'))
            expected = {'database_format_version': DATABASE_FORMAT_VERSION,
                        'source_schema_version': SOURCE_SCHEMA_VERSION,
                        'import_complete': '1'}
            if meta != expected:
                raise ValueError(f'Wikipedia cache {path}: schema metadata mismatch: '
                                 f'expected {expected!r}; found {meta!r}')
            required = {
                'wikipedia': {'cache_key', 'payload_json', 'wikidata_id'},
                'wikidata': {'qid', 'payload_json'},
                'wikidata_instance_of': {'entity_qid', 'class_qid'},
            }
            for table, columns in required.items():
                actual = {row[1] for row in db.execute(f'PRAGMA table_info({table})')}
                if actual != columns:
                    raise ValueError(f'Wikipedia cache {path}: invalid {table} columns: {sorted(actual)}')
            indexes = {row[0] for row in db.execute(
                "SELECT name FROM sqlite_master WHERE type='index'")}
            for name in ('wikipedia_wikidata_id_idx', 'wikidata_instance_of_class_idx'):
                if name not in indexes:
                    raise ValueError(f'Wikipedia cache {path}: missing index {name}')
            if db.execute('PRAGMA quick_check').fetchone()[0] != 'ok':
                raise ValueError(f'Wikipedia cache {path}: SQLite quick_check failed')
        except sqlite3.Error as exc:
            raise ValueError(f'Wikipedia cache {path}: invalid or unreadable schema: {exc}') from exc

    def _ensure_write(self):
        if self._closed:
            raise ValueError('Wikipedia cache repository is closed')
        if self.readonly:
            raise PermissionError(f'Wikipedia cache is read-only: {self.path}')

    def _fetch_one(self, table: str, id_column: str, key: str) -> dict | None:
        row = self._db.execute(f'SELECT payload_json FROM {table} WHERE {id_column}=?', (key,)).fetchone()
        return self._decode(table, key, row[0]) if row else None

    @staticmethod
    def _decode(table: str, key: str, payload: str) -> dict:
        try:
            result = json.loads(payload)
        except (json.JSONDecodeError, TypeError) as exc:
            raise ValueError(f'Corrupt {table} payload for {key!r}: {exc}') from exc
        if not isinstance(result, dict):
            raise ValueError(f'Corrupt {table} payload for {key!r}: expected JSON object')
        return result

    @staticmethod
    def _qid(qid: object, *, context: str) -> str:
        if not isinstance(qid, str) or not qid.startswith('Q') or not qid[1:].isdigit():
            raise ValueError(f'{context}: invalid QID {qid!r}')
        return qid

    def get_wikipedia(self, key: str) -> dict | None:
        return self._fetch_one('wikipedia', 'cache_key', key)

    def get_wikidata(self, qid: str) -> dict | None:
        return self._fetch_one('wikidata', 'qid', self._qid(qid, context='wikidata lookup'))

    def _fetch_many(self, table: str, id_column: str, keys: Iterable[str]) -> dict[str, dict]:
        # Deduplicate while retaining request order. Missing keys are omitted.
        requested = list(dict.fromkeys(keys))
        found: dict[str, dict] = {}
        for start in range(0, len(requested), MAX_SQL_PARAMETERS):
            chunk = requested[start:start + MAX_SQL_PARAMETERS]
            placeholders = ','.join('?' for _ in chunk)
            for key, payload in self._db.execute(
                    f'SELECT {id_column},payload_json FROM {table} '
                    f'WHERE {id_column} IN ({placeholders})', chunk):
                found[key] = self._decode(table, key, payload)
        return {key: found[key] for key in requested if key in found}

    def get_wikipedia_many(self, keys: Iterable[str]) -> dict[str, dict]:
        return self._fetch_many('wikipedia', 'cache_key', keys)

    def get_wikidata_many(self, qids: Iterable[str]) -> dict[str, dict]:
        requested = list(qids)
        for qid in requested:
            self._qid(qid, context='wikidata bulk lookup')
        return self._fetch_many('wikidata', 'qid', requested)

    @staticmethod
    def _payload(entry: dict, context: str) -> str:
        if not isinstance(entry, dict):
            raise ValueError(f'{context}: entry must be a mapping')
        try:
            return json.dumps(entry, ensure_ascii=False, allow_nan=False, separators=(',', ':'))
        except (TypeError, ValueError) as exc:
            raise ValueError(f'{context}: invalid JSON payload: {exc}') from exc

    def upsert_wikipedia(self, key: str, entry: dict) -> None:
        self._ensure_write()
        if not isinstance(key, str) or not key:
            raise ValueError('Wikipedia cache key must be nonempty text')
        payload = self._payload(entry, f'wikipedia[{key!r}]')
        qid = entry.get('wikidata_id')
        if qid is not None:
            self._qid(qid, context=f'wikipedia[{key!r}].wikidata_id')
        self._db.execute('''INSERT INTO wikipedia(cache_key,payload_json,wikidata_id)
            VALUES(?,?,?) ON CONFLICT(cache_key) DO UPDATE SET
            payload_json=excluded.payload_json,wikidata_id=excluded.wikidata_id
            WHERE wikipedia.payload_json IS NOT excluded.payload_json
               OR wikipedia.wikidata_id IS NOT excluded.wikidata_id''', (key, payload, qid))

    def upsert_wikidata(self, qid: str, entry: dict) -> None:
        self._ensure_write()
        self._qid(qid, context='Wikidata upsert')
        payload = self._payload(entry, f'wikidata[{qid!r}]')
        classes = entry.get('instance_of')
        if not isinstance(classes, list):
            raise ValueError(f'wikidata[{qid!r}].instance_of must be a list')
        class_qids = {self._qid(cls, context=f'wikidata[{qid!r}].instance_of') for cls in classes}
        # A savepoint makes payload and projection atomic even if a statement fails.
        self._db.execute('SAVEPOINT wikidata_upsert')
        try:
            old = self._db.execute('SELECT payload_json FROM wikidata WHERE qid=?', (qid,)).fetchone()
            if old is None or old[0] != payload:
                self._db.execute('''INSERT INTO wikidata(qid,payload_json) VALUES(?,?)
                    ON CONFLICT(qid) DO UPDATE SET payload_json=excluded.payload_json''', (qid, payload))
                self._db.execute('DELETE FROM wikidata_instance_of WHERE entity_qid=?', (qid,))
                self._db.executemany('INSERT INTO wikidata_instance_of(entity_qid,class_qid) VALUES(?,?)',
                                     [(qid, cls) for cls in sorted(class_qids)])
            self._db.execute('RELEASE SAVEPOINT wikidata_upsert')
        except Exception:
            self._db.execute('ROLLBACK TO SAVEPOINT wikidata_upsert')
            self._db.execute('RELEASE SAVEPOINT wikidata_upsert')
            raise

    def wikipedia_linked_qids(self) -> set[str]:
        return {row[0] for row in self._db.execute(
            'SELECT DISTINCT wikidata_id FROM wikipedia WHERE wikidata_id IS NOT NULL')}

    def wikidata_instance_of_qids(self) -> set[str]:
        return {row[0] for row in self._db.execute(
            'SELECT DISTINCT class_qid FROM wikidata_instance_of')}

    def enwiki_titles_for_qids(self, qids: Iterable[str]) -> set[str]:
        titles: set[str] = set()
        for entry in self.get_wikidata_many(qids).values():
            title = entry.get('enwiki_title')
            if title:
                titles.add(str(title))
        return titles

    def counts(self) -> dict[str, int]:
        return {table: self._db.execute(f'SELECT COUNT(*) FROM {table}').fetchone()[0]
                for table in ('wikipedia', 'wikidata')}

    def commit(self) -> None:
        self._ensure_write()
        self._db.commit()

    def rollback(self) -> None:
        self._ensure_write()
        self._db.rollback()

    def close(self) -> None:
        if not self._closed:
            # Uncommitted changes are rolled back by close, not silently committed.
            self._db.close()
            self._closed = True

    def __enter__(self) -> 'WikiCacheRepository':
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.close()
