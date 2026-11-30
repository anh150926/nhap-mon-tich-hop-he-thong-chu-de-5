"""Baseline có hai mapper LMS/Finance. Chỉ thêm mapper Notification sau khi E2EH đã lưu baseline. Không tính amount ở đây.

Chủ trì: TV2. Mã việc: MAP01, EXTH.
"""

from typing import Any


def _require_non_empty_str(data: dict[str, Any], key: str) -> str:
    val = data.get(key)
    if not isinstance(val, str) or not val.strip():
        raise ValueError(f"Thiếu hoặc sai định dạng trường bắt buộc: {key}")
    return val.strip()


def _require_positive_int(data: dict[str, Any], key: str) -> int:
    val = data.get(key)
    if isinstance(val, bool) or not isinstance(val, int) or val <= 0:
        raise ValueError(f"Trường {key} phải là số nguyên dương")
    return val


def map_lms_payload(event: dict[str, object]) -> dict[str, object]:
    """Ánh xạ canonical event sang schema LMS (student_name -> full_name)."""
    event_id = _require_non_empty_str(event, "event_id")
    registration_id = _require_non_empty_str(event, "registration_id")
    payload = event.get("payload")
    if not isinstance(payload, dict):
        raise ValueError("Thiếu payload sự kiện")

    return {
        "event_id": event_id,
        "registration_id": registration_id,
        "learner_code": _require_non_empty_str(payload, "student_id"),
        "class_id": _require_non_empty_str(payload, "course_code"),
        "full_name": _require_non_empty_str(payload, "student_name"),
        "semester": _require_non_empty_str(payload, "semester"),
    }


def map_finance_payload(event: dict[str, object]) -> dict[str, object]:
    """Ánh xạ event sang schema Finance, giữ credits và không tính tiền."""
    event_id = _require_non_empty_str(event, "event_id")
    registration_id = _require_non_empty_str(event, "registration_id")
    payload = event.get("payload")
    if not isinstance(payload, dict):
        raise ValueError("Thiếu payload sự kiện")

    return {
        "event_id": event_id,
        "registration_id": registration_id,
        "payer_id": _require_non_empty_str(payload, "student_id"),
        "course_ref": _require_non_empty_str(payload, "course_code"),
        "credits": _require_positive_int(payload, "credits"),
        "semester": _require_non_empty_str(payload, "semester"),
    }


MAPPERS = {
    "map_lms_payload": map_lms_payload,
    "map_finance_payload": map_finance_payload,
}