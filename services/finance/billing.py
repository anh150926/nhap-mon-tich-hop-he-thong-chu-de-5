"""Nghiệp vụ tính học phí thuộc Finance; tiền là số nguyên VND.

Chủ trì: TV3. Mã việc: FIN01.
"""
from __future__ import annotations

import json
from pathlib import Path


DEFAULT_SEED_PATH = Path(__file__).resolve().parents[2] / "data" / "seed_data.json"


class PriceNotFoundError(LookupError):
    """Ngoại lệ khi không tìm thấy đơn giá theo (course_ref, semester)."""


def load_tuition_rates(seed_path: str | Path | None = None) -> dict[tuple[str, str], int]:
    """Nạp bảng đơn giá học phí từ tệp seed_data.json."""
    path = Path(seed_path) if seed_path is not None else DEFAULT_SEED_PATH
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    rates: dict[tuple[str, str], int] = {}
    for item in data.get("tuition_rates", []):
        course_code = str(item["course_code"]).strip()
        semester = str(item["semester"]).strip()
        unit_price = item["unit_price"]
        if isinstance(unit_price, bool) or not isinstance(unit_price, int) or unit_price <= 0:
            raise ValueError(f"Đơn giá không hợp lệ cho {course_code} ({semester}): {unit_price}")
        rates[(course_code, semester)] = unit_price
    return rates


def calculate_amount(credits: int, unit_price: int) -> int:
    """Kiểm tra dữ liệu và tính học phí (số nguyên VND)."""
    if isinstance(credits, bool) or not isinstance(credits, int) or credits <= 0:
        raise ValueError("Số tín chỉ (credits) phải là số nguyên dương.")
    if isinstance(unit_price, bool) or not isinstance(unit_price, int) or unit_price <= 0:
        raise ValueError("Đơn giá (unit_price) phải là số nguyên dương.")
    return credits * unit_price


def find_unit_price(
    course_ref: str,
    semester: str,
    seed_path: str | Path | None = None,
) -> int:
    """Tra đơn giá giả lập của Finance theo mã học phần và học kỳ."""
    course_key = course_ref.strip() if isinstance(course_ref, str) else ""
    semester_key = semester.strip() if isinstance(semester, str) else ""
    if not course_key or not semester_key:
        raise PriceNotFoundError("Thiếu mã học phần hoặc học kỳ để tra đơn giá.")

    rates = load_tuition_rates(seed_path)
    key = (course_key, semester_key)
    if key not in rates:
        raise PriceNotFoundError(
            f"Không tìm thấy đơn giá cho học phần '{course_key}' trong học kỳ '{semester_key}'."
        )
    return rates[key]
