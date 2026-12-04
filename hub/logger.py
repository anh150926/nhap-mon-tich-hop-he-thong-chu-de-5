"""Persistent SQLite delivery log for the Integration Hub.

TV3 / LOG01 owns this module. The Hub calls the public functions below and
never reads the databases owned by LMS, Finance, or other services.
"""
from __future__ import annotations

import os
import sqlite3
import sys
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def _database_path() -> Path:
    """Resolve the profile-specific log DB, honoring explicit configuration."""
    configured = os.environ.get("HUB_LOG_DB_PATH")
    if configured:
        return Path(configured).expanduser()

    runtime_dir = os.environ.get("DEMO_DATA_DIR") or os.environ.get("RUNTIME_DIR")
    base_dir = Path(runtime_dir).expanduser() if runtime_dir else PROJECT_ROOT / "runtime" / "default"
    return base_dir / "hub_logs.db"


def _connect() -> sqlite3.Connection:
    path = _database_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path), timeout=5.0)
    conn.row_factory = sqlite3.Row
    return conn


def _initialize(conn: sqlite3.Connection) -> None:
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS delivery_logs (
            log_id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_id TEXT NOT NULL,
            target TEXT NOT NULL,
            status TEXT NOT NULL,
            http_status INTEGER,
            error TEXT,
            duration_ms INTEGER NOT NULL CHECK (duration_ms >= 0),
            timestamp TEXT NOT NULL
        )
        """
    )
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_delivery_logs_event_id "
        "ON delivery_logs(event_id, log_id)"
    )


def record_delivery(
    event_id: str,
    target: str,
    status: str,
    http_status: int | None,
    error: str | None,
    duration_ms: float,
) -> None:
    """Persist one delivery attempt; repeated event/target pairs are retained."""
    if not isinstance(event_id, str) or not event_id.strip():
        raise ValueError("event_id must be a non-empty string")
    if not isinstance(target, str) or not target.strip():
        raise ValueError("target must be a non-empty string")
    if not isinstance(status, str) or not status.strip():
        raise ValueError("status must be a non-empty string")
    if http_status is not None and (isinstance(http_status, bool) or not isinstance(http_status, int)):
        raise ValueError("http_status must be an integer or None")
    if duration_ms < 0:
        raise ValueError("duration_ms must be non-negative")

    timestamp = datetime.now(timezone.utc).isoformat()
    try:
        with closing(_connect()) as conn, conn:
            _initialize(conn)
            conn.execute(
                """
                INSERT INTO delivery_logs (
                    event_id, target, status, http_status, error, duration_ms, timestamp
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (event_id.strip(), target.strip(), status.strip(), http_status, error, int(duration_ms), timestamp),
            )
    except (sqlite3.Error, OSError) as exc:
        # Logging is observational; a log DB failure must not interrupt Hub routing.
        print(f"Hub delivery log write failed: {exc}", file=sys.stderr)


def list_deliveries(event_id: str | None = None) -> list[dict[str, Any]]:
    """Return all recorded attempts in insertion order, optionally by event."""
    with closing(_connect()) as conn, conn:
        _initialize(conn)
        if event_id is None:
            rows = conn.execute("SELECT * FROM delivery_logs ORDER BY log_id").fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM delivery_logs WHERE event_id = ? ORDER BY log_id",
                (event_id,),
            ).fetchall()
    return [
        {
            "event_id": row["event_id"],
            "target": row["target"],
            "status": row["status"],
            "http_status": row["http_status"],
            "error": row["error"],
            "duration_ms": row["duration_ms"],
            "timestamp": row["timestamp"],
        }
        for row in rows
    ]
