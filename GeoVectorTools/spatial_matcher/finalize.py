"""Final match selection with shared matches for coordinate-identical OSM entities."""

from __future__ import annotations

from dataclasses import dataclass
import logging
from typing import Any

from .candidates import DEFAULT_CANDIDATE_TABLE, _quote_identifier
from .postgis import GEOGRAPHY_COLUMN, ROW_ID_COLUMN, SpatialIndexTables
from .reverse import DEFAULT_REVERSE_MATCH_TABLE

LOGGER = logging.getLogger(__name__)

DEFAULT_FORWARD_BEST_TABLE = "spatial_match_forward_best"
DEFAULT_FINAL_TABLE = "spatial_match_final"


@dataclass(frozen=True, slots=True)
class FinalMatchTable:
    """Metadata for final matches, including shared-coordinate assignments."""

    schema: str
    forward_best_table: str
    final_table: str
    forward_best_rows: int
    mutual_best_rows: int
    final_rows: int
    shared_coordinate_rows: int = 0


class PostGISFinalMatchBuilder:
    """Select one-to-one winners, then share matches at identical OSM coordinates."""

    def __init__(
            self, connection: Any, *, candidate_table: str = DEFAULT_CANDIDATE_TABLE,
            reverse_best_table: str = DEFAULT_REVERSE_MATCH_TABLE,
            forward_best_table: str = DEFAULT_FORWARD_BEST_TABLE,
            final_table: str = DEFAULT_FINAL_TABLE, ) -> None:
        self._connection = connection
        self._candidate_table = candidate_table
        self._reverse_best_table = reverse_best_table
        self._forward_best_table = forward_best_table
        self._final_table = final_table

    def build(self, *, tables: SpatialIndexTables) -> FinalMatchTable:
        """Build final matches from the forward and reverse candidate results.

        Phase 9 selects the best and second-best plausible OSM candidate for each
        external point and records whether the best pair is also the reverse-best
        pair.

        Phase 10 conservatively enforces one-to-one assignment by allowing only
        the strongest forward winner for each OSM point. Mutual-best status is
        retained as diagnostic evidence but is not a hard requirement.

        Phase 11 expands final matches to otherwise-unmatched OSM rows at
        identical coordinates, provided reverse matching independently chose
        the same external feature for those rows.
        """
        try:
            self._build_forward_best(tables.schema)
            self._build_final(tables.schema)
            shared = self._expand_identical_coordinates(tables)
            counts = self._counts(tables.schema)
            self._connection.commit()
        except Exception:
            self._connection.rollback()
            raise

        if shared:
            LOGGER.warning("Shared external matches assigned to %d additional coordinate-identical OSM entities", shared)
        return FinalMatchTable(schema=tables.schema, forward_best_table=self._forward_best_table,
            final_table=self._final_table, forward_best_rows=counts[0], mutual_best_rows=counts[1],
            final_rows=counts[2], shared_coordinate_rows=shared, )

    def _build_forward_best(self, schema_name: str) -> None:
        schema = _quote_identifier(schema_name)
        candidates = f"{schema}.{_quote_identifier(self._candidate_table)}"
        reverse_best = f"{schema}.{_quote_identifier(self._reverse_best_table)}"
        forward_best = f"{schema}.{_quote_identifier(self._forward_best_table)}"

        cursor = self._connection.cursor()
        try:
            cursor.execute(f"DROP TABLE IF EXISTS {forward_best} CASCADE")
            cursor.execute(f"""
                    CREATE UNLOGGED TABLE {forward_best} AS
                    WITH ranked AS (
                        SELECT
                            c.*,
                            ROW_NUMBER() OVER (
                                PARTITION BY external_row_id
                                ORDER BY
                                    score ASC,
                                    distance_m ASC,
                                    osm_row_id ASC
                            ) AS score_rank,
                            LEAD(score) OVER (
                                PARTITION BY external_row_id
                                ORDER BY
                                    score ASC,
                                    distance_m ASC,
                                    osm_row_id ASC
                            ) AS second_best_score
                        FROM {candidates} AS c
                        WHERE plausible
                          AND score IS NOT NULL
                    )
                    SELECT
                        r.external_row_id,
                        r.osm_row_id,
                        r.distance_m,
                        r.match_field_delta,
                        r.score,
                        r.second_best_score,
                        CASE
                            WHEN r.second_best_score IS NULL THEN NULL
                            ELSE r.second_best_score - r.score
                        END AS score_margin,
                        (
                            rb.osm_row_id IS NOT NULL
                            AND rb.external_row_id = r.external_row_id
                        ) AS mutual_best
                    FROM ranked AS r
                    LEFT JOIN {reverse_best} AS rb
                      ON rb.osm_row_id = r.osm_row_id
                    WHERE r.score_rank = 1
                """)
            cursor.execute(f"CREATE UNIQUE INDEX "
                           f"{_quote_identifier(self._forward_best_table + '_external_idx')} "
                           f"ON {forward_best} (external_row_id)")
            cursor.execute(f"CREATE INDEX "
                           f"{_quote_identifier(self._forward_best_table + '_osm_idx')} "
                           f"ON {forward_best} (osm_row_id)")
            cursor.execute(f"ANALYZE {forward_best}")
        finally:
            cursor.close()

    def _build_final(self, schema_name: str) -> None:
        """Keep at most one external winner for each OSM feature."""
        schema = _quote_identifier(schema_name)
        forward_best = f"{schema}.{_quote_identifier(self._forward_best_table)}"
        final = f"{schema}.{_quote_identifier(self._final_table)}"

        cursor = self._connection.cursor()
        try:
            cursor.execute(f"DROP TABLE IF EXISTS {final} CASCADE")
            cursor.execute(f"""
                    CREATE UNLOGGED TABLE {final} AS
                    SELECT
                        external_row_id,
                        osm_row_id,
                        distance_m,
                        match_field_delta,
                        score,
                        second_best_score,
                        score_margin,
                        mutual_best
                    FROM (
                        SELECT
                            f.*,
                            ROW_NUMBER() OVER (
                                PARTITION BY osm_row_id
                                ORDER BY
                                    mutual_best DESC,
                                    score ASC,
                                    distance_m ASC,
                                    external_row_id ASC
                            ) AS osm_rank
                        FROM {forward_best} AS f
                    ) AS ranked
                    WHERE osm_rank = 1
                """)
            cursor.execute(f"CREATE UNIQUE INDEX "
                           f"{_quote_identifier(self._final_table + '_osm_idx')} "
                           f"ON {final} (osm_row_id)")
            cursor.execute(f"CREATE INDEX "
                           f"{_quote_identifier(self._final_table + '_external_idx')} "
                           f"ON {final} (external_row_id)")
            cursor.execute(f"ANALYZE {final}")
        finally:
            cursor.close()

    def _expand_identical_coordinates(self, tables: SpatialIndexTables) -> int:
        """Share a winner with otherwise-unmatched OSM rows at identical locations.

        An extra recipient must independently select that same external record
        in reverse matching. This preserves the reverse plausibility gate and
        avoids propagating a prominence to an entity whose best external match
        is different. Existing matches are never replaced.
        """
        schema = _quote_identifier(tables.schema)
        final = f"{schema}.{_quote_identifier(self._final_table)}"
        osm = f"{schema}.{_quote_identifier(tables.osm_table)}"
        reverse_best = f"{schema}.{_quote_identifier(self._reverse_best_table)}"
        row_id = _quote_identifier(ROW_ID_COLUMN)
        geog = _quote_identifier(GEOGRAPHY_COLUMN)

        cursor = self._connection.cursor()
        try:
            # Snapshot the original winning pairs so newly added rows cannot
            # recursively propagate to other rows.
            cursor.execute(f"""
                WITH additional AS (
                    SELECT DISTINCT ON (other.{row_id})
                        winner.external_row_id,
                        other.{row_id} AS osm_row_id,
                        rb.distance_m,
                        rb.match_field_delta,
                        rb.score,
                        winner.second_best_score,
                        winner.score_margin,
                        TRUE AS mutual_best
                    FROM {final} AS winner
                    JOIN {osm} AS original ON original.{row_id} = winner.osm_row_id
                    JOIN {osm} AS other ON other.{row_id} <> original.{row_id}
                        AND ST_Equals(other.{geog}::geometry, original.{geog}::geometry)
                    JOIN {reverse_best} AS rb ON rb.osm_row_id = other.{row_id}
                        AND rb.external_row_id = winner.external_row_id
                    LEFT JOIN {final} AS existing ON existing.osm_row_id = other.{row_id}
                    WHERE existing.osm_row_id IS NULL
                    ORDER BY other.{row_id}, winner.score ASC,
                             winner.external_row_id ASC
                )
                INSERT INTO {final} (
                    external_row_id, osm_row_id, distance_m, match_field_delta,
                    score, second_best_score, score_margin, mutual_best
                )
                SELECT external_row_id, osm_row_id, distance_m, match_field_delta,
                       score, second_best_score, score_margin, mutual_best
                FROM additional
                ON CONFLICT (osm_row_id) DO NOTHING
            """)
            count = cursor.rowcount
            cursor.execute(f"ANALYZE {final}")
            return count
        finally:
            cursor.close()

    def _counts(self, schema_name: str) -> tuple[int, int, int]:
        schema = _quote_identifier(schema_name)
        forward_best = f"{schema}.{_quote_identifier(self._forward_best_table)}"
        final = f"{schema}.{_quote_identifier(self._final_table)}"

        cursor = self._connection.cursor()
        try:
            cursor.execute(f"""
                    SELECT
                        (SELECT COUNT(*)::bigint FROM {forward_best}),
                        (
                            SELECT COUNT(*)::bigint
                            FROM {forward_best}
                            WHERE mutual_best
                        ),
                        (SELECT COUNT(*)::bigint FROM {final})
                """)
            row = cursor.fetchone()
        finally:
            cursor.close()

        if row is None:
            return 0, 0, 0
        return tuple(int(value) for value in row)
