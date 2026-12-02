"""SQLite persistence and idempotency for mock notifications."""
from __future__ import annotations

import json
import os
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator


PROJECT_ROOT = Path(__file__).resolve().parents[2]


class EventConflictError(Exception):
    """An event or registration ID was reused with conflicting content."""


def get_default_db_path() -> str:
    explicit = os.getenv("NOTIFICATION_DB_PATH")
    if explicit:
        return explicit
    runtime_dir = os.getenv("DEMO_DATA_DIR") or os.getenv("RUNTIME_DIR")
    if runtime_dir:
        return str(Path(runtime_dir) / "notification.db")
    arch = os.getenv("ARCH", "").strip().lower()
    if arch in {"p2p", "hub"}:
        suffix = "4app" if os.getenv("ENABLE_NOTIFICATION", "0") == "1" else "3app"
        profile = f"{arch}_{suffix}"
    else:
        profile = "default"
    return str(PROJECT_ROOT / "runtime" / profile / "notification.db")


@contextmanager
def _connect(db_path: str) -> Iterator[sqlite3.Connection]:
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path), timeout=10)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def initialize_database(db_path: str) -> None:
    with _connect(db_path) as conn:
        conn.execute(
            """CREATE TABLE IF NOT EXISTS notifications (
                notification_id TEXT PRIMARY KEY,
                event_id TEXT NOT NULL UNIQUE,
                registration_id TEXT NOT NULL UNIQUE,
                recipient TEXT NOT NULL,
                channel TEXT NOT NULL CHECK(channel = 'mock'),
                content TEXT NOT NULL,
                status TEXT NOT NULL,
                payload_canonical TEXT NOT NULL,
                created_at TEXT NOT NULL
            )"""
        )
        conn.commit()


def _record(row: sqlite3.Row) -> dict[str, object]:
    return {
        "notification_id": row["notification_id"],
        "event_id": row["event_id"],
        "registration_id": row["registration_id"],
        "recipient": row["recipient"],
        "channel": row["channel"],
        "content": row["content"],
        "status": row["status"],
    }


def create_or_get_notification(db_path: str, data: dict[str, str]) -> tuple[dict[str, object], bool]:
    initialize_database(db_path)
    canonical = json.dumps(
        {key: data[key] for key in ("registration_id", "recipient", "channel", "content")},
        sort_keys=True,
        ensure_ascii=False,
    )
    with _connect(db_path) as conn:
        conn.execute("BEGIN IMMEDIATE")
        existing = conn.execute(
            "SELECT * FROM notifications WHERE event_id = ?", (data["event_id"],)
        ).fetchone()
        if existing is not None:
            if existing["payload_canonical"] == canonical:
                return _record(existing), False
            raise EventConflictError("event_id already exists with different notification content")

        registration = conn.execute(
            "SELECT event_id FROM notifications WHERE registration_id = ?",
            (data["registration_id"],),
        ).fetchone()
        if registration is not None:
            raise EventConflictError("registration_id already belongs to another event_id")

        notification_id = str(uuid.uuid4())
        created_at = datetime.now(timezone.utc).isoformat()
        conn.execute(
            """INSERT INTO notifications (
                notification_id, event_id, registration_id, recipient, channel,
                content, status, payload_canonical, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                notification_id, data["event_id"], data["registration_id"],
                data["recipient"], data["channel"], data["content"],
                "SIMULATED", canonical, created_at,
            ),
        )
        conn.commit()
        row = conn.execute(
            "SELECT * FROM notifications WHERE notification_id = ?", (notification_id,)
        ).fetchone()
        assert row is not None
        return _record(row), True


def list_records(db_path: str, event_id: str | None = None, registration_id: str | None = None) -> list[dict[str, object]]:
    initialize_database(db_path)
    query = "SELECT * FROM notifications"
    clauses: list[str] = []
    values: list[str] = []
    if event_id is not None:
        clauses.append("event_id = ?")
        values.append(event_id)
    if registration_id is not None:
        clauses.append("registration_id = ?")
        values.append(registration_id)
    if clauses:
        query += " WHERE " + " AND ".join(clauses)
    query += " ORDER BY created_at, notification_id"
    with _connect(db_path) as conn:
        return [_record(row) for row in conn.execute(query, values).fetchall()]
