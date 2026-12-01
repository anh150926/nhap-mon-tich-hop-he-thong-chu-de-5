"""SQLite riêng cho LMS; DB sinh dưới runtime/<cấu_hình>/, không commit.
Chống lặp theo event_id và registration_id; bảo vệ đồng thời nguyên tử và đóng connection rõ ràng.

Chủ trì: TV2. Mã việc: LMS01.
"""

import os
import sqlite3
import time
import uuid
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SQLITE_TIMEOUT_SECONDS = 30.0

CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS enrollments (
    enrollment_id TEXT PRIMARY KEY,
    event_id TEXT UNIQUE NOT NULL,
    registration_id TEXT UNIQUE NOT NULL,
    learner_code TEXT NOT NULL,
    class_id TEXT NOT NULL,
    full_name TEXT NOT NULL,
    semester TEXT NOT NULL,
    status TEXT NOT NULL
)
"""


def get_default_db_path() -> str:
    env_path = os.getenv("LMS_DB_PATH")
    if env_path:
        return env_path

    data_dir = os.getenv("DEMO_DATA_DIR") or os.getenv("RUNTIME_DIR")
    if data_dir:
        return str(Path(data_dir) / "lms.db")

    profile = os.getenv("DEMO_PROFILE", "default")
    return str(PROJECT_ROOT / "runtime" / profile / "lms.db")


def _open_connection(db_path: str) -> sqlite3.Connection:
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(
        str(path),
        timeout=SQLITE_TIMEOUT_SECONDS,
        isolation_level=None,
    )
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA busy_timeout = 30000")
    return conn


def _begin_immediate(conn: sqlite3.Connection, max_retries: int = 30) -> None:
    for attempt in range(max_retries):
        try:
            conn.execute("BEGIN IMMEDIATE")
            return
        except sqlite3.OperationalError as exc:
            if "locked" in str(exc).lower() and attempt < max_retries - 1:
                time.sleep(0.01 * (attempt + 1))
                continue
            raise


def _classify_existing(
    conn: sqlite3.Connection, data: dict[str, Any]
) -> tuple[str, dict[str, Any]] | None:
    row = conn.execute(
        "SELECT * FROM enrollments WHERE event_id = ?", (data["event_id"],)
    ).fetchone()
    if row:
        existing = dict(row)
        same_payload = (
            existing["registration_id"] == data["registration_id"]
            and existing["learner_code"] == data["learner_code"]
            and existing["class_id"] == data["class_id"]
            and existing["full_name"] == data["full_name"]
            and existing["semester"] == data["semester"]
        )
        if same_payload:
            return "duplicate", existing
        return "conflict", {
            "message": "event_id đã tồn tại nhưng nội dung nghiệp vụ không khớp."
        }

    reg_row = conn.execute(
        "SELECT * FROM enrollments WHERE registration_id = ?",
        (data["registration_id"],),
    ).fetchone()
    if reg_row:
        return "conflict", {
            "message": "registration_id đã thuộc về một event_id khác."
        }
    return None


def initialize_database(db_path: str) -> None:
    """Tạo schema/ràng buộc SQLite riêng và đóng kết nối rõ ràng."""
    conn = _open_connection(db_path)
    try:
        _begin_immediate(conn)
        conn.execute(CREATE_TABLE_SQL)
        conn.execute("COMMIT")
    except Exception:
        if conn.in_transaction:
            conn.execute("ROLLBACK")
        raise
    finally:
        conn.close()


def create_or_get_enrollment(
    db_path: str, data: dict[str, Any]
) -> tuple[str, dict[str, Any]]:
    """
    Thực hiện kiểm tra–tạo bản ghi nguyên tử trong transaction BEGIN IMMEDIATE.
    - ("created", record): Tạo mới thành công (201)
    - ("duplicate", record): Trùng event_id và khớp payload nghiệp vụ (200)
    - ("conflict", error_info): Trùng event_id khác payload, hoặc trùng registration_id khác event_id (409)
    """
    conn = _open_connection(db_path)
    try:
        _begin_immediate(conn)
        conn.execute(CREATE_TABLE_SQL)

        existing_outcome = _classify_existing(conn, data)
        if existing_outcome is not None:
            conn.execute("COMMIT")
            return existing_outcome

        record = {
            "enrollment_id": str(uuid.uuid4()),
            "event_id": data["event_id"],
            "registration_id": data["registration_id"],
            "learner_code": data["learner_code"],
            "class_id": data["class_id"],
            "full_name": data["full_name"],
            "semester": data["semester"],
            "status": "ENROLLED",
        }
        try:
            conn.execute(
                """
                INSERT INTO enrollments (
                    enrollment_id, event_id, registration_id,
                    learner_code, class_id, full_name, semester, status
                ) VALUES (
                    :enrollment_id, :event_id, :registration_id,
                    :learner_code, :class_id, :full_name, :semester, :status
                )
                """,
                record,
            )
            conn.execute("COMMIT")
            return "created", record
        except sqlite3.IntegrityError:
            if conn.in_transaction:
                conn.execute("ROLLBACK")
            fallback_outcome = _classify_existing(conn, data)
            if fallback_outcome is not None:
                return fallback_outcome
            raise
    except Exception:
        if conn.in_transaction:
            conn.execute("ROLLBACK")
        raise
    finally:
        conn.close()


def list_records(
    db_path: str,
    event_id: str | None = None,
    registration_id: str | None = None,
) -> list[dict[str, object]]:
    """Tra cứu bản ghi để đối soát qua API và đóng kết nối rõ ràng."""
    initialize_database(db_path)
    query = "SELECT * FROM enrollments WHERE 1=1"
    params: list[Any] = []
    if event_id:
        query += " AND event_id = ?"
        params.append(event_id)
    if registration_id:
        query += " AND registration_id = ?"
        params.append(registration_id)

    conn = _open_connection(db_path)
    try:
        rows = conn.execute(query, params).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()