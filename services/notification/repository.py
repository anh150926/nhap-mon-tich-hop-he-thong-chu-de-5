"""SQLite persistence for simulated notifications; no external delivery."""
from __future__ import annotations

import json
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator


class EventConflictError(Exception):
    """An event was replayed with different notification data."""


@contextmanager
def _connect(db_path: str) -> Iterator[sqlite3.Connection]:
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path), timeout=5.0)
    conn.row_factory = sqlite3.Row
    try:
        with conn:
            yield conn
    finally:
        conn.close()


def _payload_key(registration_id: str, recipient: str, channel: str, content: str) -> str:
    return json.dumps(
        {"registration_id": registration_id, "recipient": recipient, "channel": channel, "content": content},
        sort_keys=True,
        ensure_ascii=False,
    )


def _row_to_dict(row: sqlite3.Row) -> dict[str, object]:
    return {
        "notification_id": row["notification_id"],
        "event_id": row["event_id"],
        "registration_id": row["registration_id"],
        "recipient": row["recipient"],
        "channel": row["channel"],
        "content": row["content"],
        "status": row["status"],
        "created_at": row["created_at"],
    }


def initialize_database(db_path: str) -> None:
    with _connect(db_path) as conn:
        conn.execute(
            """CREATE TABLE IF NOT EXISTS notifications (
                notification_id TEXT PRIMARY KEY,
                event_id TEXT NOT NULL UNIQUE,
                registration_id TEXT NOT NULL,
                recipient TEXT NOT NULL,
                channel TEXT NOT NULL CHECK(channel = 'mock'),
                content TEXT NOT NULL,
                status TEXT NOT NULL CHECK(status = 'SIMULATED'),
                payload_key TEXT NOT NULL,
                created_at TEXT NOT NULL
            )"""
        )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_notifications_registration_id "
            "ON notifications(registration_id)"
        )


def create_or_get_notification(
    db_path: str, *, event_id: str, registration_id: str, recipient: str, channel: str, content: str
) -> tuple[dict[str, object], bool]:
    key = _payload_key(registration_id, recipient, channel, content)
    with _connect(db_path) as conn:
        conn.execute("BEGIN IMMEDIATE")
        row = conn.execute("SELECT * FROM notifications WHERE event_id = ?", (event_id,)).fetchone()
        if row is not None:
            if row["payload_key"] == key:
                return _row_to_dict(row), False
            raise EventConflictError(f"event_id '{event_id}' đã tồn tại với nội dung thông báo khác.")
        registration = conn.execute(
            "SELECT event_id FROM notifications WHERE registration_id = ?", (registration_id,)
        ).fetchone()
        if registration is not None:
            raise EventConflictError(f"registration_id '{registration_id}' đã thuộc về một event_id khác.")
        notification_id = str(uuid.uuid4())
        created_at = datetime.now(timezone.utc).isoformat()
        conn.execute(
            """INSERT INTO notifications (
                notification_id, event_id, registration_id, recipient, channel,
                content, status, payload_key, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, 'SIMULATED', ?, ?)""",
            (notification_id, event_id, registration_id, recipient, channel, content, key, created_at),
        )
        created = conn.execute(
            "SELECT * FROM notifications WHERE notification_id = ?", (notification_id,)
        ).fetchone()
        assert created is not None
        return _row_to_dict(created), True


def list_records(
    db_path: str, event_id: str | None = None, registration_id: str | None = None
) -> list[dict[str, object]]:
    query = "SELECT * FROM notifications"
    clauses: list[str] = []
    params: list[str] = []
    if event_id is not None:
        clauses.append("event_id = ?")
        params.append(event_id)
    if registration_id is not None:
        clauses.append("registration_id = ?")
        params.append(registration_id)
    if clauses:
        query += " WHERE " + " AND ".join(clauses)
    query += " ORDER BY created_at, notification_id"
    with _connect(db_path) as conn:
        rows = conn.execute(query, params).fetchall()
    return [_row_to_dict(row) for row in rows]
