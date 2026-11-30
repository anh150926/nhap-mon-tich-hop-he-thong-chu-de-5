"""SQLite riêng cho LMS; DB sinh dưới runtime/<cấu_hình>/, không commit.
Chống lặp theo event_id và registration_id; cùng ID khác payload trả xung đột.

Chủ trì: TV2. Mã việc: LMS01.
"""

import os
import sqlite3
import uuid
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def get_default_db_path() -> str:
    env_path = os.getenv("LMS_DB_PATH")
    if env_path:
        return env_path

    runtime_dir = os.getenv("RUNTIME_DIR")
    if runtime_dir:
        return str(Path(runtime_dir) / "lms.db")

    profile = os.getenv("DEMO_PROFILE", "default")
    return str(PROJECT_ROOT / "runtime" / profile / "lms.db")


def _get_connection(db_path: str) -> sqlite3.Connection:
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path))
    conn.row_factory = sqlite3.Row
    return conn


def initialize_database(db_path: str) -> None:
    """Tạo schema/ràng buộc SQLite riêng."""
    with _get_connection(db_path) as conn:
        conn.execute(
            """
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
        )
        conn.commit()


def create_or_get_enrollment(
    db_path: str, data: dict[str, Any]
) -> tuple[str, dict[str, Any]]:
    """
    Trả về:
    - ("created", record): Tạo mới thành công (201)
    - ("duplicate", record): Trùng event_id và khớp payload nghiệp vụ (200)
    - ("conflict", error_info): Trùng event_id khác payload, hoặc trùng registration_id khác event_id (409)
    """
    initialize_database(db_path)
    with _get_connection(db_path) as conn:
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
        conn.commit()
        return "created", record


def list_records(
    db_path: str,
    event_id: str | None = None,
    registration_id: str | None = None,
) -> list[dict[str, object]]:
    """Tra cứu bản ghi để đối soát qua API."""
    initialize_database(db_path)
    query = "SELECT * FROM enrollments WHERE 1=1"
    params: list[Any] = []
    if event_id:
        query += " AND event_id = ?"
        params.append(event_id)
    if registration_id:
        query += " AND registration_id = ?"
        params.append(registration_id)

    with _get_connection(db_path) as conn:
        rows = conn.execute(query, params).fetchall()
        return [dict(r) for r in rows]