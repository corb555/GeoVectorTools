from __future__ import annotations

from pathlib import Path
import sqlite3
from typing import Mapping


def initialize_stats_db(db_path: Path) -> None:
    """Create the shared pipeline statistics schema if needed."""
    db_path.parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(db_path) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS runs (
                run_id TEXT PRIMARY KEY,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS step_stats (
                run_id TEXT NOT NULL,
                step TEXT NOT NULL,
                metric TEXT NOT NULL,
                value_numeric REAL,
                value_text TEXT,
                recorded_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY (run_id, step, metric),
                FOREIGN KEY (run_id) REFERENCES runs(run_id)
            )
        """)


def write_step_stats(
        db_path: Path, run_id: str, step: str, metrics: Mapping[str, object], ) -> None:
    """
    Persist aggregate statistics for one pipeline step.

    Numeric values are stored in ``value_numeric``; all other values are stored
    in ``value_text``. Existing metrics for the same run/step are replaced so a
    restarted step can safely publish its final statistics again.
    """
    run_id = run_id.strip()
    step = step.strip()

    if not run_id:
        raise ValueError("run_id must not be empty")
    if not step:
        raise ValueError("step must not be empty")

    initialize_stats_db(db_path)

    rows = []
    for metric, value in metrics.items():
        metric = str(metric).strip()
        if not metric:
            raise ValueError("Statistic metric name must not be empty")

        if isinstance(value, bool):
            value_numeric = 1.0 if value else 0.0
            value_text = None
        elif isinstance(value, (int, float)):
            value_numeric = float(value)
            value_text = None
        elif value is None:
            value_numeric = None
            value_text = None
        else:
            value_numeric = None
            value_text = str(value)

        rows.append((run_id, step, metric, value_numeric, value_text))

    with sqlite3.connect(db_path) as conn:
        conn.execute("INSERT OR IGNORE INTO runs (run_id) VALUES (?)", (run_id,), )
        conn.executemany("""
            INSERT INTO step_stats (
                run_id, step, metric, value_numeric, value_text
            )
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(run_id, step, metric) DO UPDATE SET
                value_numeric = excluded.value_numeric,
                value_text = excluded.value_text,
                recorded_at = CURRENT_TIMESTAMP
        """, rows)
