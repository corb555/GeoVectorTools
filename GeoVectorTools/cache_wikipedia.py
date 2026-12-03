#!/usr/bin/env python3
"""
Fetch raw Wikipedia/Wikidata metadata for OSM feature names.

This utility is acquisition-only. It updates a shared local JSON cache with raw
Wikipedia/Wikidata facts matching the name. A separate process is used to
validate whether the Wikipedia data is for the desired entity.

{
    "schema_version": 2,
    "wikipedia": {
        "lang:Requested Title": {
            "resolved_title": str,
            "wikipedia_length": int | None,
            "wikipedia_links": int | None,
            "summary": str,
            "disambiguation": bool,
            "disambiguation_links": list[str],
            "wikipedia_lat": float | None,
            "wikipedia_lon": float | None,
            "wikidata_id": str | None,
            "missing": bool
        }
    },
    "wikidata": {
        "Q123": {
            "instance_of": list[str],
            "wikidata_sitelink_count": int,
            "enwiki_title": str | None,
            "wikidata_lat": float | None,
            "wikidata_lon": float | None
        }
    }
}

Wikipedia cache identity remains the normalized title requested by this pipeline:
    "lang:Requested Title"

Wikidata cache identity is the QID itself.

DATA INTEGRITY:
Required API fields raise if missing. Do not hide schema/programming errors with
fabricated defaults. Optional API fields use explicit documented absence states.
Unknown numeric data is represented by None, never by 0.
"""

from __future__ import annotations

import argparse
import logging
from pathlib import Path
import re
import sys
import time
from typing import Any, Dict, Set, Tuple
from urllib.parse import unquote, urlparse

import pandas as pd
from tqdm import tqdm
from GeoVectorTools.wikipedia import (
    Wikipedia,
    fetch_wikidata_entities_sqlite,
)
import yaml
from GeoVectorTools.wiki_cache_repository import WikiCacheRepository


LOGGER = logging.getLogger("CacheWikipedia")


def _phase_progress(name: str) -> None:
    """Show the active acquisition phase without adding a permanent log row."""
    print(f"{name}: working...", end="\r", file=sys.stderr, flush=True)



def read_validated_csv(path: Path, *, required_columns, **read_csv_kwargs) -> pd.DataFrame:
    """Read a CSV with distinct file, header, and column diagnostics.

    A header-only CSV is structurally valid; the caller decides whether zero
    data rows are acceptable. Does not alter the input or create missing fields.
    """
    try:
        size = path.stat().st_size
    except FileNotFoundError as exc:
        raise ValueError(f"Input CSV does not exist: {path}") from exc
    except OSError as exc:
        raise ValueError(f"Cannot access input CSV {path}: {exc}") from exc

    if size == 0:
        raise ValueError(f"Input CSV is empty (0 bytes): {path}. Expected a header row.")

    try:
        dataframe = pd.read_csv(path, **read_csv_kwargs)
    except pd.errors.EmptyDataError as exc:
        raise ValueError(f"Input CSV has no readable header (blank or whitespace-only): {path}") from exc
    except pd.errors.ParserError as exc:
        raise ValueError(f"Input CSV cannot be parsed: {path}: {exc}") from exc
    except (OSError, UnicodeError) as exc:
        raise ValueError(f"Cannot read input CSV {path}: {exc}") from exc

    missing = [column for column in dict.fromkeys(required_columns)
               if column not in dataframe.columns]
    if missing:
        raise ValueError(
            f"{path.name} is missing column(s) {missing}. "
            f"Available columns: {list(dataframe.columns)}"
        )
    return dataframe


def _progress_bar(name: str, total: int, unit: str):
    """Create the standard low-noise progress display used by this tool."""
    return tqdm(
        total=total,
        desc=name,
        unit=unit,
        mininterval=2.0,
        maxinterval=10.0,
        leave=False,
        dynamic_ncols=True,
        bar_format="{desc}: {percentage:5.1f}% {n_fmt}/{total_fmt} "
                   "[{elapsed}<{remaining}, {rate_fmt}]",
    )


def _format_elapsed(seconds: float) -> str:
    """Format elapsed seconds for compact phase summaries."""
    total_seconds = max(int(round(seconds)), 0)
    hours, remainder = divmod(total_seconds, 3600)
    minutes, secs = divmod(remainder, 60)
    if hours:
        return f"{hours}h {minutes:02d}m {secs:02d}s"
    if minutes:
        return f"{minutes}m {secs:02d}s"
    return f"{secs}s"


def _percent(part: int, total: int) -> float:
    """Return a percentage while handling an empty logical work set."""
    return (100.0 * part / total) if total else 100.0


def _print_phase_summary(phase_name: str, rows: list[tuple[str, object]]) -> None:
    """Record detailed acquisition statistics only in DEBUG output."""
    LOGGER.debug("%s complete", phase_name)
    for label, value in rows:
        LOGGER.debug("  %s: %s", label, value)


def _word_forms(term: str) -> Set[str]:
    """Return simple singular/plural forms used for context suppression."""
    term = term.casefold().strip()
    forms = {term}
    if term.endswith("s") and len(term) > 1:
        forms.add(term[:-1])
    else:
        forms.add(f"{term}s")
    return forms

def normalize_fallback_title(item_name: str) -> str:
    """Normalize an OSM name for fallback Wikipedia lookup."""
    return " ".join(item_name.replace("#", " ").split())

def replace_lookup_phrases(
        item_name: str, sub_category: str | None,
        normalize_phrases: Dict[str, Dict[str, object]], ) -> str:
    """Replace complete phrases in a fallback name using category rules.

    Rules run once each in YAML order. Matching is case-insensitive, accepts
    whitespace between phrase words, and requires word boundaries around the
    entire phrase. Source and replacement text are literal, not regex syntax.
    Replacement capitalization is exactly as configured. No length limit applies.

    Args:
        item_name: Normalized fallback feature name.
        sub_category: Exact category key, or None when unavailable.
        normalize_phrases: Validated category rules from the YAML file.

    Returns:
        Name with configured replacements applied and whitespace normalized.
    """
    rule = normalize_phrases.get(sub_category, {}) if sub_category else {}
    name = item_name
    for replacement in rule.get("replacements", []):
        phrase = r"\s+".join(re.escape(word) for word in replacement["from"].split())
        pattern = rf"(?<!\w){phrase}(?!\w)"
        target = " ".join(replacement["to"].split())
        name = re.sub(pattern, lambda match: target, name, flags=re.IGNORECASE)
    return " ".join(name.split())

def augment_lookup_name(
        item_name: str, sub_category: str | None,
        augment_context: Dict[str, Dict[str, object]], ) -> str:
    """Add configured category context to short ambiguous fallback names."""
    name = item_name.strip()
    if not sub_category:
        return name

    rule = augment_context.get(sub_category)
    if not rule or len(name) > int(rule["max_length"]):
        return name

    words = {word.casefold().strip(".,;:!?()[]{}\"'") for word in name.split() if
        word.strip(".,;:!?()[]{}\"'")}

    suppress_terms = list(str(rule["append"]).split()) + list(rule.get("synonyms", []))
    for term in suppress_terms:
        for term_word in str(term).split():
            if words & _word_forms(term_word):
                return name

    return f"{name} {str(rule['append']).strip()}"

def parse_wiki_tag(
        row, wiki_col: str, name_col: str, sub_category_col: str,
        augment_context: Dict[str, Dict[str, object]],
        normalize_phrases: Dict[str, Dict[str, object]] | None = None, ) -> Tuple[str, str] | None:
    """Parse a reference or preprocess a fallback title.

    Explicit Wikipedia references bypass all category rules. Fallback names
    undergo whitespace normalization, phrase replacement, then augmentation.

    Args:
        row: Input feature row.
        wiki_col: Column containing explicit Wikipedia references.
        name_col: Column containing the fallback feature name.
        sub_category_col: Column containing the exact category key.
        augment_context: Short-name augmentation rules.
        normalize_phrases: Optional phrase replacement rules.

    Returns:
        Language and lookup title, or None if neither reference nor name exists.
    """
    value = row.get(wiki_col)

    if not pd.isna(value) and str(value).strip():
        val_str = str(value).strip()

        if val_str.startswith("http"):
            parsed_url = urlparse(val_str)
            host = parsed_url.netloc
            path = parsed_url.path
            lang = host.split(".")[0]
            title = unquote(path.split("/wiki/")[-1]).split("#")[0].replace("_", " ")
            return lang, title

        if ":" in val_str:
            parts = val_str.split(":", 1)
            if 2 <= len(parts[0]) <= 4 and parts[0].isalpha():
                lang = parts[0]
                title = parts[1].split("#")[0].replace("_", " ")
                return lang, title

        title = val_str.split("#")[0].replace("_", " ")
        return "en", title

    item_name = row.get(name_col)
    if not pd.isna(item_name) and str(item_name).strip():
        sub_category = row.get(sub_category_col)
        if pd.isna(sub_category):
            sub_category = None

        category = str(sub_category).strip() if sub_category is not None else None
        title = normalize_fallback_title(str(item_name))
        title = replace_lookup_phrases(title, category, normalize_phrases or {})
        title = augment_lookup_name(title, category, augment_context)
        return "en", title

    return None

def parse_wikidata_tag(value: object) -> str | None:
    """Parse an OSM Wikidata tag or Wikidata URL into a QID."""
    if pd.isna(value) or not str(value).strip():
        return None

    text = str(value).strip()

    if text.startswith("http"):
        parsed = urlparse(text)
        text = parsed.path.rstrip("/").split("/")[-1]
    elif ":" in text:
        prefix, suffix = text.split(":", 1)
        if prefix.casefold() in {"wikidata", "wd"}:
            text = suffix

    text = text.strip()
    text = "".join(char for char in text if char.isalnum())
    if not text.startswith("Q") or not text[1:].isdigit():
        raise ValueError(f"Invalid Wikidata ID: {value!r}")

    return text

def trace_lookup_rows(df, args, preprocessing: Dict[str, Any]) -> Set[str]:
    """Report preprocessing and cached results for selected feature names.

    Args:
        df: Input rows with parsed_wiki already populated.
        args: CLI arguments, including repeatable trace_name values.
        preprocessing: Validated preprocessing configuration.

    Returns:
        Final titles to trace during Wikipedia fetching in the selected language.
    """
    if not args.trace_name:
        return set()
    wanted = {name.strip().casefold() for name in args.trace_name}
    matched = set()
    titles = set()
    print(f"[lookup trace] preprocessing file: {args.preprocessing_config.resolve()}")
    print(f"[lookup trace] cache file: {args.cache_file.resolve()}")
    print(
        f"[lookup trace] configured phrase categories: "
        f"{list(preprocessing['normalize_phrases'])!r}")
    for index, row in df.iterrows():
        raw_name = row.get(args.name_col)
        if pd.isna(raw_name) or str(raw_name).strip().casefold() not in wanted:
            continue
        matched.add(str(raw_name).strip().casefold())
        raw_category = row.get(args.category_col)
        category = None if pd.isna(raw_category) else str(raw_category).strip()
        wiki = row.get(args.wiki_col)
        explicit = not pd.isna(wiki) and bool(str(wiki).strip())
        print(f"[lookup trace] row={index!r}, name={raw_name!r}, category={category!r}")
        print(f"  explicit Wikipedia={wiki!r}; Wikidata={row.get(args.wikidata_col)!r}")
        if explicit:
            print("  Preprocessing BYPASSED: nonblank explicit Wikipedia reference.")
        else:
            normalized = normalize_fallback_title(str(raw_name))
            print(f"  normalized name: {normalized!r}")
            rule = preprocessing['normalize_phrases'].get(category)
            print(
                f"  phrase rule: {rule!r}" if rule else "  NO phrase rule for this exact category.")
            current = normalized
            for replacement in (rule or {}).get('replacements', []):
                single = {category: {'replacements': [replacement]}}
                updated = replace_lookup_phrases(current, category, single)
                print(f"  replacement {replacement!r}: {current!r} -> {updated!r} "
                      f"({'changed' if updated != current else 'no change'})")
                current = updated
            augmentation = preprocessing['augment_context'].get(category)
            augmented = augment_lookup_name(current, category, preprocessing['augment_context'])
            print(f"  augmentation rule: {augmentation!r}; result: {augmented!r}")
        parsed = row['parsed_wiki']
        print(f"  final parsed lookup: {parsed!r}")
        if not parsed:
            continue
        lang, title = parsed
        if lang != args.lang:
            print(f"  SKIPPED: lookup language {lang!r} differs from --lang {args.lang!r}.")
            continue
        titles.add(title)
        key = f"{lang}:{title}"
        print(f"  lookup key: {key!r}")
    for name in sorted(wanted - matched):
        print(
            f"[lookup trace] No input row matches {name!r} (exact name, ignoring case/outer "
            f"spaces).")
    return titles

def load_lookup_preprocessing(config_path: Path) -> Dict[str, Any]:
    """Load and validate category-specific lookup preprocessing rules.

    Args:
        config_path: YAML containing optional ``augment_context`` and
            ``normalize_phrases`` mappings. Existing augmentation-only files
            remain valid.

    Returns:
        Configuration containing both rule mappings.

    Raises:
        ValueError: If the file cannot be read or rules are invalid.
    """
    if not config_path.exists():
        raise ValueError(f"Wikipedia lookup preprocessing config not found: {config_path}")

    try:
        with config_path.open("r", encoding="utf-8") as file:
            data = yaml.safe_load(file) or {}
    except OSError as exc:
        raise ValueError(
            f"Unable to read Wikipedia lookup preprocessing config: {config_path}: {exc}") from exc
    except yaml.YAMLError as exc:
        raise ValueError(
            f"Invalid YAML in Wikipedia lookup preprocessing config: {config_path}: {exc}") from exc

    if not isinstance(data, dict):
        raise ValueError("Lookup preprocessing YAML root must be a mapping")

    augment_context = data.get("augment_context", {})
    if not isinstance(augment_context, dict):
        raise ValueError("'augment_context' must be a mapping")

    for sub_category, rule in augment_context.items():
        if not isinstance(rule, dict):
            raise ValueError(f"augment_context.{sub_category} must be a mapping")
        if "max_length" not in rule or "append" not in rule:
            raise ValueError(f"augment_context.{sub_category} requires 'max_length' and 'append'")
        if not isinstance(rule["max_length"], int) or rule["max_length"] < 1:
            raise ValueError(
                f"augment_context.{sub_category}.max_length must be a positive integer")
        if not isinstance(rule["append"], str) or not rule["append"].strip():
            raise ValueError(f"augment_context.{sub_category}.append must be a non-empty string")

        synonyms = rule.get("synonyms", [])
        if not isinstance(synonyms, list) or not all(isinstance(v, str) for v in synonyms):
            raise ValueError(f"augment_context.{sub_category}.synonyms must be a list of strings")

    normalize_phrases = data.get("normalize_phrases", {})
    if not isinstance(normalize_phrases, dict):
        raise ValueError("'normalize_phrases' must be a mapping")
    for sub_category, rule in normalize_phrases.items():
        path = f"normalize_phrases.{sub_category}"
        if not isinstance(sub_category, str) or not sub_category.strip():
            raise ValueError("normalize_phrases category keys must be non-empty strings")
        if not isinstance(rule, dict) or "replacements" not in rule:
            raise ValueError(f"{path} requires a 'replacements' list")
        if not isinstance(rule["replacements"], list):
            raise ValueError(f"{path}.replacements must be a list")
        for index, replacement in enumerate(rule["replacements"]):
            entry_path = f"{path}.replacements[{index}]"
            if not isinstance(replacement, dict):
                raise ValueError(f"{entry_path} must be a mapping")
            for field in ("from", "to"):
                value = replacement.get(field)
                if not isinstance(value, str) or not value.strip():
                    raise ValueError(f"{entry_path}.{field} must be a non-empty string")

    return {"augment_context": augment_context, "normalize_phrases": normalize_phrases}


def write_marker_file(path: Path) -> None:
    """Atomically create or refresh the profile-specific success marker."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = path.with_suffix(path.suffix + ".tmp")

    try:
        temp_path.write_text("", encoding="utf-8")
        temp_path.replace(path)
    except OSError as exc:
        try:
            temp_path.unlink(missing_ok=True)
        except OSError:
            pass
        raise ValueError(f"Unable to write marker file {path}: {exc}") from exc



def read_force_titles(path: Path) -> list[str]:
    """Read one Wikipedia title per line; ignore blank and comment lines."""
    try:
        lines = path.read_text(encoding="utf-8-sig").splitlines()
    except OSError as exc:
        raise ValueError(f"Cannot read forced-title list {path}: {exc}") from exc
    except UnicodeError as exc:
        raise ValueError(f"Forced-title list is not UTF-8: {path}: {exc}") from exc
    titles = [line.strip() for line in lines
              if line.strip() and not line.lstrip().startswith("#")]
    if not titles:
        raise ValueError(f"Forced-title list contains no titles: {path}")
    return titles


def deduplicate_titles(titles: list[str]) -> list[str]:
    """Keep first spelling, ignoring case and surrounding whitespace."""
    seen: set[str] = set()
    result = []
    for title in titles:
        title = title.strip()
        key = title.casefold()
        if key not in seen:
            seen.add(key)
            result.append(title)
    return result


def add_cli_arguments(parser: argparse.ArgumentParser) -> None:
    """Register operation-specific command-line arguments."""
    parser.add_argument("--input", type=Path, help="Input feature CSV")
    parser.add_argument("--cache-file", type=Path, help="Existing SQLite Wikipedia/Wikidata cache", )
    parser.add_argument("--project", help="Project name for Wikimedia User-Agent")
    parser.add_argument("--email", help="Contact email for Wikimedia User-Agent")
    parser.add_argument("--lang", default="en", help="Wikipedia language code")
    parser.add_argument("--name-col", default="name", help="Feature name column")
    parser.add_argument("--category-col", default="category",
        help="Sub-category column used only for lookup preprocessing", )
    parser.add_argument("--wiki-col", default="wikipedia", help="Wikipedia tag column")
    parser.add_argument("--wikidata-col", default="wikidata", help="Wikidata tag column")
    parser.add_argument("--preprocessing-config", type=Path, help=f"Lookup preprocessing YAML ", )
    parser.add_argument("--marker-file", type=Path,
        help="Profile-specific marker file written after a successful cache update", )
    parser.add_argument("--dry-run", action="store_true",
        help="Show lookup preprocessing and API requests without HTTP or file writes", )
    parser.add_argument("--fallback-search", action="store_true",
        help=("Enable fallback Wikipedia intitle search for exact-title misses "
              "(disabled by default)"), )
    parser.add_argument("--force", action="append", default=[], metavar="TITLE",
        help="Refresh this Wikipedia title directly, bypassing its cached result; "
             "repeat for multiple titles. Runs a targeted acquisition without the input CSV.", )
    parser.add_argument("--force-file", type=Path, metavar="PATH",
        help="UTF-8 text file containing one Wikipedia title per line; "
             "blank lines and # comments are ignored. Can be combined with --force.", )
    parser.add_argument("--trace-name", action="append", default=[], metavar="NAME",
        help="Trace an exact input feature name (case-insensitive); repeat for multiple names", )
    parser.add_argument("--verify-cache-only", action="store_true",
        help="Read-only validation: fail on unexpected cache misses without HTTP or writes", )


def execute_cli(args: argparse.Namespace) -> int | None:
    """Execute the operation with parsed arguments and return its original status."""
    from GeoVectorTools.cli_commands.errors import usage_error as _cli_usage_error
    # Keep normal builds quiet; detailed phase statistics are opt-in.
    LOGGER.setLevel(logging.DEBUG if args.verbose else logging.WARNING)
    if not LOGGER.handlers:
        handler = logging.StreamHandler(sys.stderr)
        handler.setFormatter(logging.Formatter("%(levelname)s: %(message)s"))
        LOGGER.addHandler(handler)
    LOGGER.propagate = False
    # Library phase diagnostics use the same opt-in verbosity as the CLI.
    wikipedia_logger = logging.getLogger("GeoVectorTools.wikipedia")
    wikipedia_logger.setLevel(LOGGER.level)
    wikipedia_logger.handlers = LOGGER.handlers.copy()
    wikipedia_logger.propagate = False
    headers = {"User-Agent": f"{args.project} (Contact: {args.email})"}

    try:
        forced_titles = list(args.force)
        if args.force_file is not None:
            forced_titles.extend(read_force_titles(args.force_file))
    except ValueError as exc:
        _cli_usage_error(str(exc))
    if forced_titles and any(not title.strip() for title in forced_titles):
        _cli_usage_error("--force titles must be non-empty")
    forced_titles = deduplicate_titles(forced_titles)

    if forced_titles and args.verify_cache_only:
        _cli_usage_error("--force cannot be combined with --verify-cache-only")
    if not forced_titles and not args.dry_run and not args.verify_cache_only and args.marker_file is None:
        _cli_usage_error("--marker-file is required for a normal cache update")
    if not forced_titles and args.input is None:
        _cli_usage_error("--input is required unless --force is specified")

    repository = None
    wikipedia = None
    try:
        job_started = time.monotonic()
        if forced_titles:
            # Targeted repair deliberately skips the normal full-input acquisition.
            # The existing record is retained until an API result replaces it.
            titles = forced_titles
            keys = [f"{args.lang}:{title}" for title in titles]
            wikipedia = Wikipedia(args.cache_file, headers, dry_run=args.dry_run,
                fallback_search=args.fallback_search, trace_titles=set(titles))
            wikipedia.load()
            prior = {key: wikipedia.cached_wikipedia(args.lang, title)[1]
                     for key, title in zip(keys, titles)}
            print(f"Forced Wikipedia refresh: {len(keys)} title(s)")
            related_titles: set[str] = set()
            refreshed_qids: set[str] = set()
            for key, entry in wikipedia.lookup_many(keys, force_keys=set(keys)):
                before = prior[key]
                previous_state = ("ABSENT" if before is None else
                                  "MISSING" if before.get("missing") else
                                  "DISAMBIGUATION" if before.get("disambiguation") else "ARTICLE")
                if args.dry_run:
                    print(f"  {key}: {previous_state} -> DRY RUN (no changes)")
                    continue
                if entry is None:
                    raise ValueError(f"Forced lookup returned no result: {key}")
                state = ("MISSING" if entry.get("missing") else
                         "DISAMBIGUATION" if entry.get("disambiguation") else "ARTICLE")
                print(f"  {key}: {previous_state} -> {state}, "
                      f"resolved={entry.get('resolved_title')!r}, "
                      f"Wikidata={entry.get('wikidata_id')!r}")
                related_titles.update(entry.get("disambiguation_links") or [])
                if args.fallback_search:
                    related_titles.update(entry.get("search_candidates") or [])
                if entry.get("wikidata_id"):
                    refreshed_qids.add(str(entry["wikidata_id"]))
            if args.dry_run:
                print("Dry run complete. No HTTP requests or cache writes.")
                return
            # Fetch newly discovered candidates normally; only explicitly forced
            # titles bypass the cache. Reuse the existing acquisition protocol.
            if related_titles:
                for _, entry in wikipedia.lookup_many(
                        f"{args.lang}:{title}" for title in sorted(related_titles)):
                    if entry and entry.get("wikidata_id"):
                        refreshed_qids.add(str(entry["wikidata_id"]))
            wikipedia.save()
            if refreshed_qids:
                fetch_wikidata_entities_sqlite(refreshed_qids, wikipedia.repository,
                    headers, phase_name="FetchForcedWikidata")
            wikipedia.save()
            if args.marker_file is not None:
                write_marker_file(args.marker_file)
            print(f"✅ Forced refresh complete: {len(keys)} title(s); "
                  f"{len(refreshed_qids)} Wikidata ID(s).")
            return
        LOGGER.debug("Reading input: %s", args.input)
        required_columns = [args.name_col, args.category_col,
            args.wiki_col, args.wikidata_col]
        df = read_validated_csv(args.input, required_columns=required_columns)

        preprocessing = load_lookup_preprocessing(args.preprocessing_config)
        augment_context = preprocessing["augment_context"]
        normalize_phrases = preprocessing["normalize_phrases"]
        df["parsed_wiki"] = df.apply(
            lambda row: parse_wiki_tag(row, args.wiki_col, args.name_col, args.category_col,
                augment_context, normalize_phrases, ), axis=1, )
        df["parsed_wikidata"] = df[args.wikidata_col].apply(parse_wikidata_tag)
        trace_titles = trace_lookup_rows(df, args, preprocessing)

        if args.dry_run:
            print("➡️ Dry-run lookup preprocessing changes:")
            changed = 0
            for _, row in df.iterrows():
                wiki_value = row.get(args.wiki_col)
                if not pd.isna(wiki_value) and str(wiki_value).strip():
                    continue
                item_name = row.get(args.name_col)
                parsed = row.get("parsed_wiki")
                if pd.isna(item_name) or not parsed:
                    continue
                _, lookup_title = parsed
                original_name = str(item_name).strip()
                if lookup_title != original_name:
                    print(f"   {original_name!r} -> {lookup_title!r}")
                    changed += 1
            print(f"   - {changed} fallback lookup names changed.")

        def filter_lang(parsed):
            return parsed if parsed and parsed[0] == args.lang else None

        df["parsed_wiki"] = df["parsed_wiki"].apply(filter_lang)

        primary_titles = {title for _, title in df["parsed_wiki"].dropna()}
        provided_qids = {qid for qid in df["parsed_wikidata"].dropna()}

        # LookupProvidedWikidata starts with Wikidata identities explicitly supplied
        # by the input data. Their enwiki sitelinks provide authoritative additional
        # titles for the primary Wikipedia lookup phase.
        repository = WikiCacheRepository.open_existing(
            args.cache_file, readonly=args.dry_run or args.verify_cache_only)
        _phase_progress("LookupProvidedWikidata")
        fetch_wikidata_entities_sqlite(
            provided_qids, repository, headers, args.dry_run,
            phase_name="LookupProvidedWikidata", fail_on_miss=args.verify_cache_only)
        provided_wikipedia_titles = repository.enwiki_titles_for_qids(provided_qids)
        primary_article_titles = primary_titles | provided_wikipedia_titles

        # Wikipedia owns cache checks, exact-title batching, disambiguation expansion,
        # and optional fallback search. Physical request sizes remain private.
        wikipedia = Wikipedia(args.cache_file, headers,
            dry_run=args.dry_run or args.verify_cache_only,
            fallback_search=args.fallback_search, trace_titles=trace_titles, )
        wikipedia.load()

        disambiguation_match_titles: set[str] = set()
        _phase_progress("LookupPrimaryArticles")
        primary_started = time.monotonic()
        primary_before = wikipedia.stats_snapshot()
        primary_disambiguation_pages = 0

        if primary_article_titles:
            progress = _progress_bar("LookupPrimaryArticles", len(primary_article_titles), "title")
            primary_keys = (f"{args.lang}:{title}" for title in sorted(primary_article_titles))
            if args.verify_cache_only:
                keys = list(primary_keys)
                misses = [key for key in keys
                          if wikipedia.repository.get_wikipedia(wikipedia._normalize_key(key)) is None]
                if misses:
                    raise ValueError(f"LookupPrimaryArticles: {len(misses)} unexpected SQLite "
                                     f"cache misses: {misses[:10]!r}; no HTTP requests made")
                primary_keys = iter(keys)
            for _, entry in wikipedia.lookup_many(primary_keys):
                if entry is not None:
                    if entry.get("disambiguation"):
                        primary_disambiguation_pages += 1
                    disambiguation_match_titles.update(entry.get("disambiguation_links") or [])
                    if args.fallback_search:
                        disambiguation_match_titles.update(entry.get("search_candidates") or [])
                progress.update(1)
            progress.close()

        primary_after = wikipedia.stats_snapshot()
        primary_elapsed = time.monotonic() - primary_started
        primary_total = primary_after["logical_lookups"] - primary_before["logical_lookups"]
        primary_hits = primary_after["cache_hits"] - primary_before["cache_hits"]
        primary_api = primary_after["exact_api_lookups"] - primary_before["exact_api_lookups"]
        primary_batches = primary_after["exact_http_batches"] - primary_before["exact_http_batches"]
        primary_disambiguation_requests = (
                primary_after["disambiguation_requests"] - primary_before[
            "disambiguation_requests"])
        primary_fallback_requests = (primary_after["fallback_search_requests"] - primary_before[
            "fallback_search_requests"])
        primary_rate = primary_total / primary_elapsed if primary_elapsed > 0 else 0.0
        primary_summary = [("Titles examined", f"{primary_total:,}"),
            ("Cache hits", f"{primary_hits:,}"),
            ("Cache hit rate", f"{_percent(primary_hits, primary_total):.1f}%"),
            ("Exact-title API lookups", f"{primary_api:,}"),
            ("Exact-title HTTP batches", f"{primary_batches:,}"),
            ("Disambiguation pages", f"{primary_disambiguation_pages:,}"),
            ("Disambiguation matches", f"{len(disambiguation_match_titles):,}"),
            ("Disambiguation HTTP requests", f"{primary_disambiguation_requests:,}"), ]
        if args.fallback_search:
            primary_summary.append(("Fallback search requests", f"{primary_fallback_requests:,}"))
        primary_summary.extend([("Elapsed", _format_elapsed(primary_elapsed)),
            ("Overall rate", f"{primary_rate:,.2f} titles/s"), ])
        _print_phase_summary("LookupPrimaryArticles", primary_summary)

        _phase_progress("LookupDisambiguationMatches")
        matches_started = time.monotonic()
        matches_before = wikipedia.stats_snapshot()
        matches_disambiguation_pages = 0

        if disambiguation_match_titles:
            progress = _progress_bar("LookupDisambiguationMatches",
                len(disambiguation_match_titles), "title", )
            disambiguation_match_keys = (f"{args.lang}:{title}" for title in
            sorted(disambiguation_match_titles))
            if args.verify_cache_only:
                keys = list(disambiguation_match_keys)
                misses = [key for key in keys
                          if wikipedia.repository.get_wikipedia(wikipedia._normalize_key(key)) is None]
                if misses:
                    raise ValueError(f"LookupDisambiguationMatches: {len(misses)} unexpected "
                                     f"SQLite cache misses: {misses[:10]!r}; no HTTP requests made")
                disambiguation_match_keys = iter(keys)
            for _, entry in wikipedia.lookup_many(disambiguation_match_keys):
                if entry is not None and entry.get("disambiguation"):
                    matches_disambiguation_pages += 1
                progress.update(1)
            progress.close()

        matches_after = wikipedia.stats_snapshot()
        matches_elapsed = time.monotonic() - matches_started
        matches_total = matches_after["logical_lookups"] - matches_before["logical_lookups"]
        matches_hits = matches_after["cache_hits"] - matches_before["cache_hits"]
        matches_api = matches_after["exact_api_lookups"] - matches_before["exact_api_lookups"]
        matches_batches = matches_after["exact_http_batches"] - matches_before["exact_http_batches"]
        matches_disambiguation_requests = (
                matches_after["disambiguation_requests"] - matches_before[
            "disambiguation_requests"])
        matches_fallback_requests = (matches_after["fallback_search_requests"] - matches_before[
            "fallback_search_requests"])
        matches_rate = matches_total / matches_elapsed if matches_elapsed > 0 else 0.0
        matches_summary = [("Titles examined", f"{matches_total:,}"),
            ("Cache hits", f"{matches_hits:,}"),
            ("Cache hit rate", f"{_percent(matches_hits, matches_total):.1f}%"),
            ("Exact-title API lookups", f"{matches_api:,}"),
            ("Exact-title HTTP batches", f"{matches_batches:,}"),
            ("Disambiguation pages encountered", f"{matches_disambiguation_pages:,}"),
            ("Disambiguation HTTP requests", f"{matches_disambiguation_requests:,}"), ]
        if args.fallback_search:
            matches_summary.append(("Fallback search requests", f"{matches_fallback_requests:,}"))
        matches_summary.extend([("Elapsed", _format_elapsed(matches_elapsed)),
            ("Overall rate", f"{matches_rate:,.2f} titles/s"), ])
        _print_phase_summary("LookupDisambiguationMatches", matches_summary)

        # Persist the completed Wikipedia acquisition before FetchResolvedWikidata
        # reloads the shared cache. Earlier writes occur only at checkpoints.
        wikipedia.save()

        # FetchResolvedWikidata collects Wikidata facts for every Wikipedia article
        # resolved above, plus the explicitly provided Wikidata identities.
        resolved_qids = wikipedia.repository.wikipedia_linked_qids()
        resolved_wikidata_qids = provided_qids | resolved_qids

        _phase_progress("FetchResolvedWikidata")
        fetch_wikidata_entities_sqlite(
            resolved_wikidata_qids, repository, headers, args.dry_run,
            phase_name="FetchResolvedWikidata", fail_on_miss=args.verify_cache_only)

        if args.dry_run or args.verify_cache_only:
            print("✅ SQLite cache validation complete; no HTTP or database writes." if
                  args.verify_cache_only else
                  "✅ Dry run complete. No HTTP requests were sent and no files were written.")
            return

        counts = repository.counts()
        wikipedia_count = counts["wikipedia"]
        wikidata_count = counts["wikidata"]

        job_elapsed = time.monotonic() - job_started
        print(
            f"✅ CacheWikipedia complete: {wikipedia_count:,} Wikipedia articles, "
            f"{wikidata_count:,} Wikidata entities; elapsed {_format_elapsed(job_elapsed)}",
            flush=True,
        )
        LOGGER.debug("Cache: %s; marker: %s", args.cache_file, args.marker_file)
        write_marker_file(args.marker_file)

    except (ValueError, OSError) as exc:
        sys.exit(f"❌ ERROR: {exc}")
    finally:
        if wikipedia is not None:
            wikipedia.close()
        if repository is not None:
            repository.close()
