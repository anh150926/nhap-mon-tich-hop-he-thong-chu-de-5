"""SQLite riêng; DB sinh dưới runtime/<cấu_hình>/, không commit.
Finance sở hữu đơn giá và công thức; chống trùng hóa đơn theo contract.

Chủ trì: TV3. Mã việc: FIN01.
"""
from __future__ import annotations

import json
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, Iterator


class EventConflictError(Exception):
    """Ngoại lệ khi trùng event_id nhưng khác payload hoặc trùng registration_id."""


@contextmanager
def _connect(db_path: str) -> Iterator[sqlite3.Connection]:
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path))
    conn.row_factory = sqlite3.Row
    try:
        with conn:
            yield conn
    finally:
        conn.close()


def _canonical_payload(
    registration_id: str,
    payer_id: str,
    course_ref: str,
    credits: int,
    semester: str,
) -> str:
    """Chuẩn hóa payload nghiệp vụ thành chuỗi JSON ổn định để đối chiếu idempotency."""
    payload = {
        "registration_id": registration_id,
        "payer_id": payer_id,
        "course_ref": course_ref,
        "credits": credits,
        "semester": semester,
    }
    return json.dumps(payload, sort_keys=True, ensure_ascii=False)


def _row_to_dict(row: sqlite3.Row) -> dict[str, object]:
    return {
        "invoice_id": row["invoice_id"],
        "event_id": row["event_id"],
        "registration_id": row["registration_id"],
        "payer_id": row["payer_id"],
        "course_ref": row["course_ref"],
        "credits": row["credits"],
        "semester": row["semester"],
        "unit_price": row["unit_price"],
        "amount": row["amount"],
        "currency": row["currency"],
        "status": row["status"],
        "created_at": row["created_at"],
    }


def initialize_database(db_path: str) -> None:
    """Tạo schema/ràng buộc SQLite riêng cho Finance."""
    with _connect(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS invoices (
                invoice_id TEXT PRIMARY KEY,
                event_id TEXT NOT NULL UNIQUE,
                registration_id TEXT NOT NULL UNIQUE,
                payer_id TEXT NOT NULL,
                course_ref TEXT NOT NULL,
                credits INTEGER NOT NULL,
                semester TEXT NOT NULL,
                unit_price INTEGER NOT NULL,
                amount INTEGER NOT NULL,
                currency TEXT NOT NULL,
                status TEXT NOT NULL,
                payload_canonical TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.commit()


def create_or_get_invoice(
    db_path: str,
    *,
    event_id: str,
    registration_id: str,
    payer_id: str,
    course_ref: str,
    credits: int,
    semester: str,
    price_lookup: Callable[[], int],
) -> tuple[dict[str, object], bool]:
    """Tạo hóa đơn mới hoặc trả lại hóa đơn cũ nếu nhận lặp hợp lệ.

    Trả về (record, created):
    - (record, True) nếu tạo mới (HTTP 201).
    - (record, False) nếu trùng event_id và cùng payload nghiệp vụ (HTTP 200).
    Ném EventConflictError (HTTP 409) nếu trùng event_id khác payload hoặc
    registration_id đã gắn với một event_id khác.
    """
    canonical = _canonical_payload(registration_id, payer_id, course_ref, credits, semester)
    with _connect(db_path) as conn:
        # Serialize read-check-insert so concurrent duplicate POSTs see the committed row.
        conn.execute("BEGIN IMMEDIATE")
        existing_event = conn.execute(
            "SELECT * FROM invoices WHERE event_id = ?",
            (event_id,),
        ).fetchone()
        if existing_event is not None:
            if existing_event["payload_canonical"] == canonical:
                return _row_to_dict(existing_event), False
            raise EventConflictError(
                f"event_id '{event_id}' đã tồn tại với nội dung nghiệp vụ khác."
            )

        existing_reg = conn.execute(
            "SELECT * FROM invoices WHERE registration_id = ?",
            (registration_id,),
        ).fetchone()
        if existing_reg is not None:
            raise EventConflictError(
                f"registration_id '{registration_id}' đã thuộc về event_id '{existing_reg['event_id']}'."
            )

        # Resolve current pricing only for a new invoice. A valid replay returns
        # its stored price snapshot even if the catalog has since changed.
        unit_price = price_lookup()
        amount = credits * unit_price
        invoice_id = str(uuid.uuid4())
        created_at = datetime.now(timezone.utc).isoformat()
        conn.execute(
            """
            INSERT INTO invoices (
                invoice_id, event_id, registration_id, payer_id, course_ref,
                credits, semester, unit_price, amount, currency, status,
                payload_canonical, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                invoice_id,
                event_id,
                registration_id,
                payer_id,
                course_ref,
                credits,
                semester,
                unit_price,
                amount,
                "VND",
                "CREATED",
                canonical,
                created_at,
            ),
        )
        conn.commit()
        created_row = conn.execute(
            "SELECT * FROM invoices WHERE invoice_id = ?",
            (invoice_id,),
        ).fetchone()
        assert created_row is not None
        return _row_to_dict(created_row), True


def list_records(
    db_path: str,
    event_id: str | None = None,
    registration_id: str | None = None,
) -> list[dict[str, object]]:
    """Tra cứu bản ghi hóa đơn để đối soát qua API."""
    query = "SELECT * FROM invoices"
    clauses: list[str] = []
    params: list[object] = []

    if event_id is not None:
        clauses.append("event_id = ?")
        params.append(event_id)
    if registration_id is not None:
        clauses.append("registration_id = ?")
        params.append(registration_id)

    if clauses:
        query += " WHERE " + " AND ".join(clauses)
    query += " ORDER BY created_at ASC, invoice_id ASC"

    with _connect(db_path) as conn:
        rows = conn.execute(query, params).fetchall()
    return [_row_to_dict(row) for row in rows]
