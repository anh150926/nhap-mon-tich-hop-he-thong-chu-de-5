import os
import sqlite3
import uuid
from pathlib import Path
from typing import Any, Optional

DEFAULT_DB_PATH = Path(__file__).resolve().parent / "lms.db"


def get_db_path() -> str:
    return os.getenv("LMS_DB_PATH", str(DEFAULT_DB_PATH))


def get_connection() -> sqlite3.Connection:
    db_path = get_db_path()
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_connection() as conn:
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


def create_or_get_enrollment(data: dict[str, Any]) -> tuple[str, dict[str, Any]]:
    """
    Trả về:
    - ("created", record): Tạo mới thành công (201)
    - ("duplicate", record): Trùng event_id và khớp dữ liệu nghiệp vụ (200)
    - ("conflict", error_info): Trùng event_id khác payload, hoặc trùng registration_id khác event_id (409)
    """
    init_db()
    with get_connection() as conn:
        # 1. Kiểm tra theo event_id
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

        # 2. Kiểm tra theo registration_id (chống 1 đăng ký gắn 2 event khác nhau)
        reg_row = conn.execute(
            "SELECT * FROM enrollments WHERE registration_id = ?",
            (data["registration_id"],),
        ).fetchone()
        if reg_row:
            return "conflict", {
                "message": "registration_id đã thuộc về một event_id khác."
            }

        # 3. Tạo mới bản ghi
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


def list_enrollments(
    registration_id: Optional[str] = None, event_id: Optional[str] = None
) -> list[dict[str, Any]]:
    init_db()
    query = "SELECT * FROM enrollments WHERE 1=1"
    params: list[Any] = []
    if registration_id:
        query += " AND registration_id = ?"
        params.append(registration_id)
    if event_id:
        query += " AND event_id = ?"
        params.append(event_id)

    with get_connection() as conn:
        rows = conn.execute(query, params).fetchall()
        return [dict(r) for r in rows]