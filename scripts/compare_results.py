"""Đọc API theo ID để đối soát; tách số quan hệ gọi khỏi số HTTP request, không đọc chéo DB.

Chủ trì: TV3. Mã việc: CMP01.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from common.config import resolve_service_url

PROFILES: dict[str, tuple[str, bool]] = {
    "p2p_3app": ("P2P", False),
    "hub_3app": ("HUB", False),
    "p2p_4app": ("P2P", True),
    "hub_4app": ("HUB", True),
}

SERVICE_OFFSETS: dict[str, int] = {
    "hub": 0,
    "academic": 1,
    "lms": 2,
    "finance": 3,
    "notification": 4,
}


def build_service_urls(base_port: int = 8000) -> dict[str, str]:
    """Xác định URL các dịch vụ từ biến môi trường hoặc base_port."""
    urls: dict[str, str] = {}
    for name, offset in SERVICE_OFFSETS.items():
        urls[name] = resolve_service_url(name, default_url=f"http://127.0.0.1:{base_port + offset}")
    return urls


def fetch_json(url: str, timeout: float = 3.0) -> dict[str, Any]:
    """Gọi HTTP GET lấy JSON từ API; không truy cập trực tiếp SQLite."""
    req = urllib.request.Request(url, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = json.loads(resp.read().decode("utf-8"))
            if not isinstance(body, dict):
                raise ValueError("JSON response phải là một object")
            return body
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {exc.code} khi gọi {url}: {body}") from exc
    except (urllib.error.URLError, OSError, ValueError) as exc:
        raise RuntimeError(f"Không thể đọc API {url}: {exc}") from exc


def _build_query(event_id: str | None = None, registration_id: str | None = None) -> str:
    params: dict[str, str] = {}
    if event_id:
        params["event_id"] = event_id
    if registration_id:
        params["registration_id"] = registration_id
    return f"?{urllib.parse.urlencode(params)}" if params else ""


def compute_connection_summary(arch: str, notification_enabled: bool) -> dict[str, Any]:
    """Tính số quan hệ tích hợp, số HTTP request nghiệp vụ và đối chiếu mô hình đủ cặp."""
    business_apps_n = 4 if notification_enabled else 3
    if arch == "P2P":
        relationships = ["Academic -> LMS", "Academic -> Finance"]
        if notification_enabled:
            relationships.append("Academic -> Notification")
    elif arch == "HUB":
        relationships = ["Academic -> Hub", "Hub -> LMS", "Hub -> Finance"]
        if notification_enabled:
            relationships.append("Hub -> Notification")
    else:
        raise ValueError(f"Kiến trúc không hợp lệ: {arch}")

    return {
        "architecture": arch,
        "notification_enabled": notification_enabled,
        "business_apps_n": business_apps_n,
        "integration_relationships_count": len(relationships),
        "integration_relationships": relationships,
        "business_http_requests_per_registration": len(relationships),
        "excluded_from_business_count": [
            "Postman/client -> Academic",
            "GET /health",
            "GET reconciliation queries (/registrations, /enrollments, /invoices, /notifications, /logs)",
            "HTTP responses",
        ],
        "theoretical_models": {
            "demo_single_source_p2p_formula": "N - 1",
            "demo_single_source_p2p_value": business_apps_n - 1,
            "full_mesh_p2p_undirected_formula": "N * (N - 1) / 2",
            "full_mesh_p2p_undirected_value": business_apps_n * (business_apps_n - 1) // 2,
            "hub_channels_formula": "N",
            "hub_channels_value": business_apps_n,
            "assumption": (
                "N là số ứng dụng nghiệp vụ (không tính Hub). Demo một nguồn (Academic) "
                "tăng tuyến tính N-1, khác mô hình lý thuyết đủ mọi cặp N(N-1)/2."
            ),
        },
    }


def reconcile_records(
    *,
    profile: str,
    registrations: list[dict[str, Any]],
    enrollments: list[dict[str, Any]],
    invoices: list[dict[str, Any]],
    notifications: list[dict[str, Any]] | None = None,
    hub_logs: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Đối soát dữ liệu giữa các ứng dụng theo registration_id và event_id."""
    arch, notif_enabled = PROFILES[profile]
    validation_errors: list[str] = []
    if not registrations:
        validation_errors.append("Không có đăng ký trong phạm vi đối soát")

    def index_records(records, service):
        indexed, registration_ids = {}, set()
        for item in records:
            if not isinstance(item, dict):
                validation_errors.append(f"{service} có bản ghi không phải JSON object")
                continue
            event_id = item.get("event_id")
            registration_id = item.get("registration_id")
            if not isinstance(event_id, str) or not event_id.strip():
                validation_errors.append(f"{service} có bản ghi thiếu event_id")
                continue
            if not isinstance(registration_id, str) or not registration_id.strip():
                validation_errors.append(f"{service} có bản ghi thiếu registration_id")
            elif registration_id in registration_ids:
                validation_errors.append(f"{service} có nhiều bản ghi cùng registration_id: {registration_id}")
            else:
                registration_ids.add(registration_id)
            if event_id in indexed:
                validation_errors.append(f"{service} có nhiều bản ghi cùng event_id: {event_id}")
            indexed[event_id] = item
        return indexed

    index_records(registrations, "Academic")
    enroll_by_event = index_records(enrollments, "LMS")
    invoice_by_event = index_records(invoices, "Finance")
    notif_by_event = index_records(notifications or [], "Notification")
    seed_path = Path(os.environ.get("SEED_FILE") or ROOT / "data/seed_data.json")
    if not seed_path.is_absolute():
        seed_path = ROOT / seed_path
    seed = json.loads(seed_path.read_text(encoding="utf-8-sig"))
    courses = {item["course_code"]: item for item in seed["courses"]}
    students = {item["student_id"]: item for item in seed["students"]}
    rates = {(item["course_code"], item["semester"]): item for item in seed["tuition_rates"]}

    logs_by_event: dict[str, list[dict[str, Any]]] = {}
    for entry in hub_logs or []:
        ev_id = str(entry.get("event_id", ""))
        if ev_id:
            logs_by_event.setdefault(ev_id, []).append(entry)

    comparisons: list[dict[str, Any]] = []
    reg_event_ids: set[str] = set()

    for reg in registrations:
        if not isinstance(reg, dict):
            continue  # index_records already recorded the malformed source record.
        ev_id = reg.get("event_id") if isinstance(reg.get("event_id"), str) else ""
        reg_id = reg.get("registration_id") if isinstance(reg.get("registration_id"), str) else ""
        if ev_id:
            reg_event_ids.add(ev_id)

        discrepancies: list[str] = []
        if not ev_id or not reg_id:
            discrepancies.append("Academic thiếu event_id/registration_id")
        if reg.get("integration_status") != "SUCCESS":
            discrepancies.append("Academic chưa ở trạng thái SUCCESS")
        expected_course = courses.get(reg.get("course_code"))
        expected_rate = rates.get((reg.get("course_code"), reg.get("semester")))
        expected_student = students.get(reg.get("student_id"))
        if expected_course is None or expected_rate is None or expected_student is None:
            discrepancies.append("Không đối chiếu được đăng ký với seed hiện hành")
        lms_item = enroll_by_event.get(ev_id)
        fin_item = invoice_by_event.get(ev_id)
        not_item = notif_by_event.get(ev_id) if notif_enabled else None
        ev_logs = logs_by_event.get(ev_id, []) if arch == "HUB" else []

        if lms_item is None:
            discrepancies.append("Thiếu bản ghi LMS theo event_id")
        else:
            if not isinstance(lms_item.get("enrollment_id"), str) or not lms_item["enrollment_id"].strip():
                discrepancies.append("LMS thiếu enrollment_id hợp lệ")
            if lms_item.get("status") != "ENROLLED":
                discrepancies.append("LMS chưa ở trạng thái ENROLLED")
            if expected_student and lms_item.get("full_name") != expected_student["student_name"]:
                discrepancies.append("LMS lệch student_name/full_name")
            if lms_item.get("registration_id") != reg_id:
                discrepancies.append("LMS lệch registration_id")
            if lms_item.get("learner_code") != reg.get("student_id"):
                discrepancies.append("LMS lệch student_id/learner_code")
            if lms_item.get("class_id") != reg.get("course_code"):
                discrepancies.append("LMS lệch course_code/class_id")
            if lms_item.get("semester") != reg.get("semester"):
                discrepancies.append("LMS lệch semester")

        if fin_item is None:
            discrepancies.append("Thiếu hóa đơn Finance theo event_id")
        else:
            if not isinstance(fin_item.get("invoice_id"), str) or not fin_item["invoice_id"].strip():
                discrepancies.append("Finance thiếu invoice_id hợp lệ")
            if fin_item.get("status") != "CREATED":
                discrepancies.append("Finance chưa ở trạng thái CREATED")
            if fin_item.get("currency") != "VND":
                discrepancies.append("Finance sai currency")
            if fin_item.get("registration_id") != reg_id:
                discrepancies.append("Finance lệch registration_id")
            if fin_item.get("payer_id") != reg.get("student_id"):
                discrepancies.append("Finance lệch student_id/payer_id")
            if fin_item.get("course_ref") != reg.get("course_code"):
                discrepancies.append("Finance lệch course_code/course_ref")
            if fin_item.get("semester") != reg.get("semester"):
                discrepancies.append("Finance lệch semester")
            credits = fin_item.get("credits")
            unit_price = fin_item.get("unit_price")
            amount = fin_item.get("amount")
            if not (type(credits) is int and credits > 0 and type(unit_price) is int
                    and unit_price > 0 and type(amount) is int and amount > 0):
                discrepancies.append("Finance thiếu/sai kiểu credits, unit_price hoặc amount")
            elif amount != credits * unit_price:
                discrepancies.append("Finance sai công thức amount != credits * unit_price")
            if expected_course and credits != expected_course["credits"]:
                discrepancies.append("Finance lệch credits so với catalog")
            if expected_rate and unit_price != expected_rate["unit_price"]:
                discrepancies.append("Finance lệch unit_price so với seed")

        if notif_enabled:
            if not_item is None:
                discrepancies.append("Thiếu thông báo Notification theo event_id")
            else:
                if not isinstance(not_item.get("notification_id"), str) or not not_item["notification_id"].strip():
                    discrepancies.append("Notification thiếu notification_id hợp lệ")
                if not_item.get("registration_id") != reg_id:
                    discrepancies.append("Notification lệch registration_id")
                if not_item.get("status") != "SIMULATED":
                    discrepancies.append("Notification không ở trạng thái SIMULATED")
                if expected_student and not_item.get("recipient") != expected_student.get("notification_recipient", expected_student.get("email")):
                    discrepancies.append("Notification sai người nhận")
                if not_item.get("channel") != "mock":
                    discrepancies.append("Notification sai channel")
                content = not_item.get("content", "")
                if not isinstance(content, str) or any(str(reg.get(key, "")) not in content for key in ("course_code", "semester")):
                    discrepancies.append("Notification thiếu/sai nội dung đăng ký")

        if arch == "HUB":
            expected_targets = {"lms", "finance"}
            if notif_enabled:
                expected_targets.add("notification")
            logged_targets = {str(item.get("target")) for item in ev_logs}
            missing_targets = sorted(expected_targets - logged_targets)
            if missing_targets:
                discrepancies.append(f"Hub /logs thiếu target: {', '.join(missing_targets)}")
            if logged_targets - expected_targets:
                discrepancies.append("Hub /logs có target ngoài cấu hình")
            if any(item.get("status") != "SUCCESS" for item in ev_logs):
                discrepancies.append("Hub /logs có lần chuyển tiếp thất bại")

        comparisons.append(
            {
                "registration_id": reg_id,
                "event_id": ev_id,
                "student_id": reg.get("student_id"),
                "course_code": reg.get("course_code"),
                "semester": reg.get("semester"),
                "integration_status": reg.get("integration_status"),
                "matched": len(discrepancies) == 0,
                "discrepancies": discrepancies,
                "targets_present": {
                    "lms": lms_item is not None,
                    "finance": fin_item is not None,
                    "notification": (not_item is not None) if notif_enabled else None,
                    "hub_logs_count": len(ev_logs) if arch == "HUB" else None,
                },
            }
        )

    orphan_lms = sorted(set(enroll_by_event) - reg_event_ids)
    orphan_finance = sorted(set(invoice_by_event) - reg_event_ids)
    orphan_notification = sorted(set(notif_by_event) - reg_event_ids) if notif_enabled else []

    matched_count = sum(1 for c in comparisons if c["matched"])
    return {
        "profile": profile,
        "summary": {
            "validation_errors": validation_errors,
            "total_registrations": len(registrations),
            "matched_registrations": matched_count,
            "mismatched_registrations": len(comparisons) - matched_count,
            "orphan_event_ids": {
                "lms": orphan_lms,
                "finance": orphan_finance,
                "notification": orphan_notification,
            },
        },
        "connection_analysis": compute_connection_summary(arch, notif_enabled),
        "comparisons": comparisons,
    }


def fetch_and_reconcile(
    *,
    profile: str,
    base_port: int = 8000,
    event_id: str | None = None,
    registration_id: str | None = None,
    timeout: float = 3.0,
) -> dict[str, Any]:
    """Đọc dữ liệu qua HTTP GET API của từng dịch vụ và đối soát."""
    arch, notif_enabled = PROFILES[profile]
    urls = build_service_urls(base_port)
    query = _build_query(event_id=event_id, registration_id=registration_id)

    def items(url):
        body = fetch_json(url, timeout=timeout)
        records = body.get("items") if isinstance(body, dict) else None
        if not isinstance(records, list) or any(not isinstance(record, dict) for record in records):
            raise RuntimeError(f"API {url} phải trả items là danh sách JSON object")
        return records

    registrations = items(f"{urls['academic']}/registrations{query}")
    enrollments = items(f"{urls['lms']}/enrollments{query}")
    invoices = items(f"{urls['finance']}/invoices{query}")

    notifications: list[dict[str, Any]] | None = None
    if notif_enabled:
        notifications = items(f"{urls['notification']}/notifications{query}")

    hub_logs: list[dict[str, Any]] | None = None
    if arch == "HUB":
        log_query = _build_query(event_id=event_id)
        hub_logs = items(f"{urls['hub']}/logs{log_query}")

    result = reconcile_records(
        profile=profile,
        registrations=registrations,
        enrollments=enrollments,
        invoices=invoices,
        notifications=notifications,
        hub_logs=hub_logs,
    )
    result["source_urls"] = {
        "academic": urls["academic"],
        "lms": urls["lms"],
        "finance": urls["finance"],
        **({"notification": urls["notification"]} if notif_enabled else {}),
        **({"hub": urls["hub"]} if arch == "HUB" else {}),
    }
    return result


def main() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--profile",
        choices=tuple(PROFILES.keys()),
        default="p2p_3app",
        help="Cấu hình kiến trúc cần đối soát qua API.",
    )
    parser.add_argument("--base-port", type=int, default=8000, help="Cổng gốc của cụm dịch vụ.")
    parser.add_argument("--event-id", default=None, help="Lọc theo event_id cụ thể.")
    parser.add_argument("--registration-id", default=None, help="Lọc theo registration_id cụ thể.")
    parser.add_argument("--timeout", type=float, default=3.0, help="Timeout mỗi lần gọi GET API (giây).")
    parser.add_argument("--output", default=None, help="Đường dẫn lưu kết quả JSON đối soát.")
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Thoát mã lỗi khác 0 nếu phát hiện sai lệch hoặc bản ghi mồ côi.",
    )
    args = parser.parse_args()

    try:
        report = fetch_and_reconcile(
            profile=args.profile,
            base_port=args.base_port,
            event_id=args.event_id,
            registration_id=args.registration_id,
            timeout=args.timeout,
        )
    except RuntimeError as exc:
        raise SystemExit(str(exc))

    rendered = json.dumps(report, indent=2, ensure_ascii=False)
    if args.output:
        out_path = Path(args.output)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(rendered + "\n", encoding="utf-8")

    print(rendered)

    if args.strict:
        summary = report["summary"]
        orphans = summary["orphan_event_ids"]
        has_orphans = any(bool(v) for v in orphans.values())
        if summary["validation_errors"] or summary["mismatched_registrations"] > 0 or has_orphans:
            raise SystemExit("Phát hiện sai lệch dữ liệu khi đối soát.")


if __name__ == "__main__":
    main()
