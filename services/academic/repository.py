"""Academic-only SQLite data and atomic business-key uniqueness (ACA01)."""
from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4


class RegistrationExists(Exception):
    def __init__(self, record: dict[str, object]):
        self.record = record
        super().__init__("Registration already exists")


class InvalidRegistration(ValueError):
    pass


@contextmanager
def connection(db_path: str | Path):
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path, timeout=10)
    conn.row_factory = sqlite3.Row
    try:
        with conn:
            yield conn
    finally:
        conn.close()


def initialize_database(db_path: str | Path) -> None:
    with connection(db_path) as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS students (
                student_id TEXT PRIMARY KEY, student_name TEXT NOT NULL,
                notification_recipient TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS courses (
                course_code TEXT PRIMARY KEY, credits INTEGER NOT NULL CHECK(credits > 0)
            );
            CREATE TABLE IF NOT EXISTS semesters (semester TEXT PRIMARY KEY);
            CREATE TABLE IF NOT EXISTS registrations (
                registration_id TEXT PRIMARY KEY, event_id TEXT UNIQUE NOT NULL,
                student_id TEXT NOT NULL, course_code TEXT NOT NULL, semester TEXT NOT NULL,
                occurred_at TEXT NOT NULL, canonical_event TEXT NOT NULL,
                integration_status TEXT NOT NULL CHECK(integration_status IN ('PENDING','SUCCESS','PARTIAL','FAILED')),
                deliveries TEXT NOT NULL DEFAULT '[]',
                UNIQUE(student_id, course_code, semester)
            );
        """)


def seed_catalog(db_path: str | Path, seed_file: str | Path, semesters: tuple[str, ...]) -> None:
    """Import only Academic catalog fields; no tuition or other service's DB."""
    seed = json.loads(Path(seed_file).read_text(encoding="utf-8-sig"))
    students, courses = seed["students"], seed["courses"]
    if not students or not courses:
        raise ValueError("Academic seed must include students and courses")
    student_rows = []
    for student in students:
        values = tuple(student.get(key) for key in ("student_id", "student_name", "notification_recipient"))
        if not all(isinstance(value, str) and value.strip() for value in values):
            raise ValueError("Invalid Academic student seed")
        student_rows.append(values)
    course_rows = []
    for course in courses:
        code, credits = course.get("course_code"), course.get("credits")
        if not isinstance(code, str) or not code.strip() or type(credits) is not int or credits <= 0:
            raise ValueError("Invalid Academic course seed")
        course_rows.append((code, credits))
    with connection(db_path) as conn:
        conn.executemany("INSERT INTO students VALUES (?, ?, ?) ON CONFLICT(student_id) DO UPDATE SET student_name=excluded.student_name, notification_recipient=excluded.notification_recipient", student_rows)
        conn.executemany("INSERT INTO courses VALUES (?, ?) ON CONFLICT(course_code) DO UPDATE SET credits=excluded.credits", course_rows)
        conn.execute("DELETE FROM semesters")
        conn.executemany("INSERT INTO semesters VALUES (?)", [(semester,) for semester in semesters])


def _record(row: sqlite3.Row) -> dict[str, object]:
    item = dict(row)
    item["event"] = json.loads(item.pop("canonical_event"))
    item["deliveries"] = json.loads(item["deliveries"])
    return item


def create_registration(db_path: str | Path, data: dict[str, str]) -> dict[str, object]:
    with connection(db_path) as conn:
        # Serialize validation + insert; equal concurrent requests cannot both dispatch.
        conn.execute("BEGIN IMMEDIATE")
        student = conn.execute("SELECT * FROM students WHERE student_id=?", (data["student_id"],)).fetchone()
        course = conn.execute("SELECT * FROM courses WHERE course_code=?", (data["course_code"],)).fetchone()
        semester = conn.execute("SELECT 1 FROM semesters WHERE semester=?", (data["semester"],)).fetchone()
        if student is None or course is None or semester is None:
            raise InvalidRegistration("Mã sinh viên, học phần hoặc kỳ học không có trong danh mục Academic.")
        key = (data["student_id"], data["course_code"], data["semester"])
        existing = conn.execute("SELECT * FROM registrations WHERE student_id=? AND course_code=? AND semester=?", key).fetchone()
        if existing:
            raise RegistrationExists(_record(existing))
        registration_id, event_id = str(uuid4()), str(uuid4())
        occurred_at = datetime.now(timezone.utc).isoformat()
        event = dict(event_id=event_id, registration_id=registration_id, occurred_at=occurred_at,
                     event_type="COURSE_REGISTERED", payload=dict(
                         **data, student_name=student["student_name"], credits=course["credits"],
                         notification_recipient=student["notification_recipient"]))
        conn.execute("""INSERT INTO registrations
            (registration_id, event_id, student_id, course_code, semester, occurred_at, canonical_event, integration_status)
            VALUES (?, ?, ?, ?, ?, ?, ?, 'PENDING')""",
            (registration_id, event_id, *key, occurred_at, json.dumps(event, ensure_ascii=False)))
        row = conn.execute("SELECT * FROM registrations WHERE registration_id=?", (registration_id,)).fetchone()
        return _record(row)


def save_delivery_result(db_path: str | Path, registration_id: str, result: dict[str, object]) -> None:
    with connection(db_path) as conn:
        conn.execute("UPDATE registrations SET integration_status=?, deliveries=? WHERE registration_id=?",
                     (result["integration_status"], json.dumps(result["deliveries"], ensure_ascii=False), registration_id))


def list_records(db_path: str | Path, event_id: str | None = None, registration_id: str | None = None) -> list[dict[str, object]]:
    query, params = "SELECT * FROM registrations WHERE 1=1", []
    for column, value in (("event_id", event_id), ("registration_id", registration_id)):
        if value is not None:
            query += f" AND {column}=?"
            params.append(value)
    with connection(db_path) as conn:
        return [_record(row) for row in conn.execute(query + " ORDER BY rowid", params).fetchall()]
