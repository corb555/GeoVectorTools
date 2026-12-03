# GeoSuite — Wikipedia Cache SQLite Detailed Design

**Status:** Proposed implementation design (Step 1); no runtime or migration code changed  
**Date:** 2026-10-19  
**Scope:** Wikipedia/Wikidata metadata persistence only; existing source acquisition, normalization, candidate matching, and outputs remain behaviorally unchanged.

## 1. Decisions and boundaries

1. Use **SQLite**, via Python's standard-library `sqlite3`, for a **regional, category-independent** metadata cache at `data/databases/US_wikipedia.sqlite`. The configured `{WIKIPEDIA_CACHE}` determines the path; it is **not derived** from `{SEGMENT}` or `{CATEGORY}`. The US database may include non-US articles.
2. Move the small, stable `wiki_categories.json` unchanged to `data/databases/wiki_categories.json`, configured through `{CATEGORY_CACHE}`. Do not migrate its content to SQLite.
3. Preserve **every existing JSON record's key, fields, field presence/absence, values, and types** on round trip. Storage layout and Python interfaces may change. Do not add Wikimedia-derived fields, invent page IDs, reinterpret titles, or rerun title-key migration.
4. Preserve the current canonical Wikipedia lookup key (`lang:requested title` after existing normalization), separate from the original `resolved_title`; preserve Wikidata QIDs verbatim. No OSM/USGS/Smithsonian ID is stored in the metadata cache; matching remains an independent downstream operation.
5. SQLite is the **authoritative runtime cache only after verified cutover**. The original ~300 MB JSON remains intact as a protected recovery source. Do not silently initialize an empty production database on a typo or missing path.
6. No match-results cache in this phase. Measure MatchWikipedia after cutover before considering one.

## 2. Current system inventory

| Component | Existing cache usage | Design response |
|---|---|---|
| `wikipedia.py` | Whole-file `load_cache` / `save_cache`, `Wikipedia.load/save`, per-title and per-QID lookups; checkpoints every 25 API batches; scans all cached Wikipedia pages for linked QIDs | Introduce SQLite repository; preserve request, normalization, missing, disambiguation, and fallback code |
| `cache_wikipedia.py` | Loads metadata repeatedly; phase order: supplied QIDs → Wikipedia article lookup → global linked QIDs; writes shared cache and final profile marker | One read-write repository session, explicit commits/checkpoints; same logical lookup sets and phases |
| `wiki_categories.py` | Reads entire metadata JSON and validates/collects all Wikidata `instance_of` QIDs; writes separate small category JSON and marker | Read identical distinct P31 set through repository, retain existing category expansion and JSON semantics |
| `match_wikipedia.py` | `Wikipedia.load`, `cached_wikipedia`, `cached_wikidata`, `cached_wikipedia_for_wikidata`; no HTTP and no metadata writes | Read-only repository and identical cached entry dictionaries; no matching-rule changes |
| LiteBuild | `{WIKIPEDIA_CACHE}` used by all three commands, `{CATEGORY_CACHE}` separately; primary per-profile markers and output CSVs | Update variables only after integration; preserve step definitions/markers |

`load_cache` and `save_cache` are used only in `cache_wikipedia.py` / `wikipedia.py`; `Wikipedia` is used only in `cache_wikipedia.py` / `match_wikipedia.py` per project-wide usage inventory. `wiki_categories.py` separately reads the raw metadata cache; it must also be converted.

## 3. Physical database schema (v1)

**Chosen strategy: full per-record JSON payload + minimal indexed projections.** This is deliberate: actual records can contain optional fallback-search fields that are not present on every entry. A full payload prevents loss of unanticipated optional attributes, while projections accelerate needed global queries. This does **not** mean reading or writing a single whole-cache JSON file.

```sql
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
```

- `cache_meta` stores an explicit **SQLite format version** and source metadata schema version `2`; these versions are distinct. Reject unknown versions, missing tables/indexes, or a partially initialized database. A completed-import marker in metadata is required before runtime opening.
- `payload_json` contains exactly the dictionary of attributes for that JSON entry. JSON numeric/null/boolean/list types are reconstructed using `json.loads`, with no synthetic defaults. Column projection is **derived**: `wikipedia.wikidata_id` is copied from the payload only when present and non-null; mismatch is corruption.
- `wikidata_instance_of` is a derived set-valued index of each entity's existing `instance_of` list. It does **not** replace that list in `payload_json`; during import/upsert validate list shape and QID values, then update the index in the **same transaction**. Duplicates in a list, if present, remain preserved in the payload (the index intentionally stores a set).
- Avoid FKs from `wikipedia.wikidata_id` to `wikidata.qid`: Wikipedia can legitimately contain a referenced QID before its entity is fetched. Preserve such states.
- Preserve case and Unicode keys by exact `TEXT`/BINARY matching. Canonicalization is performed by the existing `Wikipedia._normalize_key` acquisition layer, **never by the database**. No `NOCASE` collation.
- Columns/indexes are an optimization, not an assertion that an OSM feature matches an article.
- `CHECK(json_valid(...))` may be used if supported by the target SQLite build, but application-level decode/shape checks and full import verification are required regardless.

**Why not fully relational columns now?** Adding a column per optional Wikipedia field risks deleting or inventing information when previously unknown Wikimedia metadata appears. Row-level payloads preserve the existing semantics while indexed projections cover the known expensive queries. A later normalization step would be a separate proposal.

## 4. Repository API contract

Create one small repository module owned by the existing Wikipedia package, independent of LiteBuild/GeoFramework. Exact class/method spelling can be refined during coding; **semantics are fixed here**.

| Operation | Contract |
|---|---|
| `open_existing(path, readonly)` | Validate exact path, initialized/complete schema, integrity prerequisites. Read-only mode must not create a file. No implicit new database. |
| `get_wikipedia(key)` | Return a new Python dict reconstructed from stored payload, or `None` for absent key. Explicit cached `missing=True` is a **hit**. |
| `get_wikipedia_many(keys)` | Parameterized, chunked batch retrieval with mapping by exact key and caller-controlled ordering; avoid SQLite parameter limits. |
| `get_wikidata(qid)` / `get_wikidata_many(qids)` | Equivalent QID retrieval; no invented entries for absent QIDs. |
| `upsert_wikipedia(key, entry)` | Validate and store **complete** entry and indexed QID atomically; preserve optional fields; stage until commit. |
| `upsert_wikidata(qid, entry)` | Validate/store complete entry and replace its derived P31 index atomically; stage until commit. |
| `wikipedia_linked_qids()` | Distinct **all** non-null Wikipedia-linked QIDs across the regional cache; same universe as current `wikipedia_qids(cache)`. |
| `wikidata_instance_of_qids()` | Distinct class QIDs across **all** cached Wikidata entities; equivalent to current `collect_instance_of_qids`, with explicit malformed-record handling. |
| `enwiki_titles_for_qids(qids)` | Fetch `enwiki_title` for supplied QIDs only; preserve original missing/blank semantics. |
| `counts()` | Wikipedia and Wikidata record counts; used for summaries and import checks. |
| `commit()` / `rollback()` / `close()` | Explicit lifecycle; reader operations never mutate the DB. |

A consumer may keep a **bounded per-run LRU** of recently accessed records if profiling warrants it. Do **not** preload the whole database into a dictionary and flush it at the end. `get_*` must not return mutable references to shared internal state; callers needing to modify entries must explicitly upsert the updated record. This is critical for disambiguation-link and fallback-search completion.

## 5. Acquisition lifecycle and transactions

Preserve the existing logical sequence and outputs, including all-title/global-QID processing even when a small profile triggers the run. Optimization changes where the iteration occurs, **not which records belong to the phase**.

1. Open and validate the existing SQLite cache **read-write**. Read-only tools open independently.
2. Parse and normalize input feature titles/QIDs exactly as today. Retain same request batching, API delay, retry, fallbacks, redirect and disambiguation rules.
3. Resolve supplied QIDs through the repository, request only misses, stage newly acquired entries and commit at the existing intended checkpoint cadence (currently every 25 successful API batches) and phase boundaries.
4. Determine supplied enwiki titles from the same QIDs, process primary Wikipedia titles, collect disambiguation/search candidates, and explicitly upsert every modified entry (including entries originally loaded from cache whose links/search state was completed).
5. Query **all** Wikipedia-linked QIDs; fetch unresolved Wikidata entities using the same API behavior and commit at checkpoints and phase completion.
6. Only after every required stage completes and database commits succeed, atomically write the existing **profile-specific success marker**. A failed step must never write a success marker.

**Commit protocol:** Transactions cover finite acquired batches; checkpoints commit successful work. A failure rolls back the current uncommitted batch, not earlier committed checkpoints. No transaction is held open across HTTP calls or deliberate sleep. Cached-only runs perform **zero writes** to the SQLite tables. If a checkpoint occurs during a phase, any in-flight stage data must be handled explicitly so it isn't accidentally lost. Preserve `--dry-run`: no database modifications or markers; retain observability of the requests that would occur. Preserve `--trace-name` semantics.

**Concurrency:** Multiple readers (MatchWikipedia/GetWikiCategories) may read concurrently; a single writer owns the cache. Configure a finite `busy_timeout` and fail with an actionable lock error after timeout rather than silently retrying forever. SQLite WAL mode is a sensible runtime option for concurrent readers and writer, but its `-wal`/`-shm` sidecars and consistent backup procedure must be explicitly documented; WAL is not a substitute for backups. No cross-region sharing is implicit.

## 6. Migration utility (separate CLI, not a runtime compatibility layer)

**Inputs:** Existing JSON cache (`data/external/uswest_wikipedia_cache.json`) and requested destination (`data/databases/US_wikipedia.sqlite`). Keep source read-only. No HTTP. No dependency on working extraction outputs.

1. Validate source file exists, JSON parses, root/version is correct, and `wikipedia`/`wikidata` maps contain structurally valid keys/records. Preserve original entry contents and key strings; do **not** invoke `migrate_cache_keys` or any new title normalization.
2. Create a **new staging database** in the destination directory, not the active database. Reject an existing destination by default; do not overwrite one silently.
3. Import Wikipedia and Wikidata records in bounded transactions with transient `\r` progress. Create derived indexes and validate every indexed projection against source data.
4. Verify counts and **every record's key/value equivalence** by reading SQLite payloads back and comparing parsed dictionaries to the original JSON entries. Compare `wikipedia_linked_qids` and union of Wikidata `instance_of` with the JSON computation as a second check. Optional fields and null-versus-missing must be distinguished.
5. Execute SQLite `PRAGMA integrity_check` and foreign-key checks. Write `import_complete` metadata only after all validation succeeds; close and reopen read-only to prove the runtime contract.
6. Promote the finished staging file to the destination only if destination is absent and all checks passed. Handle failure by leaving the original JSON and any existing valid SQLite database untouched; retain/report failed staging artifacts only if useful for investigation.
7. Record verification counts, timings, and database size. Keep the original JSON protected through acceptance testing and beyond until explicitly retired.

**Memory note:** Importing a 300 MB JSON file using the current `json.load` is acceptable for the **one-time migration**; runtime tools must no longer require full-cache reads. Full equivalence verification may be implemented as a bounded second pass, if practical, but is mandatory.

## 7. Failure behavior and cache protection

| Scenario | Required behavior |
|---|---|
| Wrong path or missing SQLite DB | Fail immediately, identify path and expected initialized cache; **never** create a new empty production DB |
| Existing non-SQLite file at configured path | Fail with actionable format diagnostic; no automatic deletion/conversion |
| Wrong or incomplete schema | Fail before acquisition/matching; identify schema/version problem |
| Invalid JSON payload or projected index mismatch | Fail loudly with table/key context, not silent fallback |
| Missing individual article/QID | Normal cache miss, subject to the existing acquisition logic; read-only MatchWikipedia returns `None` as before |
| Read-only write attempt | Fail; no mutations, no HTTP from MatchWikipedia |
| API failure | Preserve committed checkpoints, roll back uncommitted changes, no success marker |
| Interrupted migration / disk full | Original JSON unaffected, no half-valid published destination |
| Locked SQLite file | Bounded wait then actionable error |
| Unexpectedly empty but formally initialized cache | Importer never publishes it when JSON source was populated; runtime must not silently reinitialize it |
| LiteBuild cleanup | Exclude all of `data/databases/` from destructive build cleanup; DB backups are independent of build outputs |

Backups should use SQLite's **online backup API** or a deliberate quiescent-copy process (especially under WAL), followed by integrity verification. Do not assume copying only the `.sqlite` file while WAL is active is safe.

## 8. Consumer integration and configuration

All regional profile commands already use `{WIKIPEDIA_CACHE}`. At cutover configure:

```yaml
WIKIPEDIA_CACHE: "data/databases/US_wikipedia.sqlite"
CATEGORY_CACHE: "data/databases/wiki_categories.json"
```

No new `{REGION}` variable is necessary, and the existing `uswest` segment/category naming is retained for output CSVs and markers. The category JSON move is a **file move only**, not a content migration or classification-policy change. The parser help/error text in all three CLIs should say “SQLite metadata cache” rather than “JSON metadata cache”.

Use explicit read-only mode in `match_wikipedia.py` and `wiki_categories.py`; the latter continues to modify **only** `wiki_categories.json`. Preserve the existing MatchWikipedia ACCEPT/REJECT/UNCERTAIN evaluation, SQL-free Python classification logic, and outputs (`*_wikipedia_enrich.csv`, diagnostics CSV, validated TSV). Marker files still represent per-profile successful completion, not the database file itself.

**LiteBuild dependency note:** Changing the configured cache path does not make it a normal disposable output. Depend on existing markers to preserve step ordering. Confirm that a cache database change which matters to downstream results causes the appropriate producer marker to refresh; do not rely on SQLite mtime alone or cause every match job to rerun merely because a warm cache was opened.

## 9. Launch gate and regression tests

**Baseline:** `uswest_placenames` previously reported 557/557 supplied Wikidata hits, 237,933/237,933 resolved Wikidata hits, zero Wikidata API lookups, and ~42 s for CacheWikipedia. Record the existing Wikipedia lookup hit/miss counters separately; the supplied log does not establish their values.

1. **Data preservation:** 100% of JSON Wikipedia/Wikidata records reconstruct exactly; count, keys, field presence, and values identical. Index-derived global QID/P31 sets equal JSON implementation.
2. **Warm-cache parity:** Identical Wikipedia and Wikidata hit/miss counts for representative `uswest_placenames` and other category profiles; **zero migration-induced misses**. Run offline or with HTTP guarded to detect unexpected requests rather than silently filling them.
3. **MatchWikipedia parity:** Same feature input/config/category JSON produces equivalent accepted rows, diagnostics, and validated TSV content; compare data including reason codes and candidate details, allowing only explicitly documented nondeterministic runtime metadata (if any).
4. **GetWikiCategories parity:** Same discovered P31 set and identical resulting category JSON when run in a controlled no-network, fully cached case; existing recursive expansion unchanged.
5. **Negative tests:** Missing DB, incomplete schema, corrupt entry, malformed list, permission-denied DB, locked writer, failed import, interrupted acquisition, unchanged-cache/no-write, and partially acquired disambiguation metadata.
6. **Performance:** Compare wall-clock time and I/O for CacheWikipedia and MatchWikipedia against the JSON baseline; expect substantially better warm-cache results but do not set an invented numeric threshold before measuring.
7. **Safety:** Check original JSON still byte-identical and a restorable SQLite backup exists before production cutover.

## 10. Implementation slices (after approval of this design)

| Slice | Deliverable | Tick/tock |
|---|---|---|
| A | SQLite schema, repository primitives, and importer | Import representative sample, then full protected JSON copy; exhaustive parity and negative-path tests |
| B | `wikipedia.py` persistence integration | Cached-read and synthetic miss/update tests; verify modified disambiguation/search metadata is persisted |
| C | `cache_wikipedia.py` integration | Offline warm-cache run, hit-rate parity and time; test interruption/checkpoints |
| D | `wiki_categories.py` integration | Compare P31 sets and unchanged category JSON |
| E | `match_wikipedia.py` integration | Read-only DB, byte/data comparisons of enrichment and diagnostic outputs |
| F | Config cutover | Set `{WIKIPEDIA_CACHE}` / `{CATEGORY_CACHE}`, run selected profiles, validate markers and backups |

Only approved slices produce code; each slice is built, exercised, evaluated, and refined before the next. Do not preserve long-term JSON runtime compatibility: the importer is an explicit offline migration tool.

## 11. Design review points

The following are **implementation verification items**, not invitations to change behavior:

- Inventory every optional attribute actually found in the full original JSON; payload strategy preserves them regardless.
- Verify historical `CACHE_SCHEMA_VERSION == 2` assumptions and valid records with cached missing pages.
- Check whether `Wikipedia.lookup_many` mutates cached entries in-place during fallback/disambiguation completion: every mutation needs an explicit SQLite upsert.
- Validate per-record P31 shape and all-ID behavior against `wiki_categories.collect_instance_of_qids` before replacing its global scan.
- Confirm `GetWikiCategories` does not need the full entity payload for any task beyond P31 enumeration.
- Confirm relative `data/databases/` resolves consistently for all LiteBuild commands and is excluded from all cleanup paths.
- Capture golden output files and Wikipedia hit counters **before** editing production tools.

**Non-negotiable acceptance principle:** Preserve source cache information and pipeline decisions exactly; redesign only persistence, access interfaces, and their necessary orchestration.
