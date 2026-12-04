"""Kiểm thử đơn vị cho script đối soát API (TV3 / CMP01)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from scripts.compare_results import compute_connection_summary, reconcile_records


def test_connection_summary_counts_and_formulas() -> None:
    p2p_3 = compute_connection_summary("P2P", False)
    assert p2p_3["integration_relationships_count"] == 2
    assert p2p_3["business_http_requests_per_registration"] == 2
    assert p2p_3["theoretical_models"]["full_mesh_p2p_undirected_value"] == 3

    p2p_4 = compute_connection_summary("P2P", True)
    assert p2p_4["integration_relationships_count"] == 3
    assert p2p_4["theoretical_models"]["full_mesh_p2p_undirected_value"] == 6

    hub_3 = compute_connection_summary("HUB", False)
    assert hub_3["integration_relationships_count"] == 3
    assert hub_3["theoretical_models"]["hub_channels_value"] == 3

    hub_4 = compute_connection_summary("HUB", True)
    assert hub_4["integration_relationships_count"] == 4
    assert hub_4["theoretical_models"]["hub_channels_value"] == 4


def test_reconcile_records_matches_3app_and_4app() -> None:
    reg = {
        "registration_id": "reg-1",
        "event_id": "evt-1",
        "student_id": "SV001",
        "course_code": "THHT01",
        "semester": "2026-1",
        "integration_status": "SUCCESS",
    }
    enroll = {
        "enrollment_id": "enr-1",
        "full_name": "Sinh viên giả lập 01",
        "status": "ENROLLED",
        "event_id": "evt-1",
        "registration_id": "reg-1",
        "learner_code": "SV001",
        "class_id": "THHT01",
        "semester": "2026-1",
    }
    invoice = {
        "invoice_id": "inv-1",
        "status": "CREATED",
        "currency": "VND",
        "event_id": "evt-1",
        "registration_id": "reg-1",
        "payer_id": "SV001",
        "course_ref": "THHT01",
        "credits": 3,
        "semester": "2026-1",
        "unit_price": 500000,
        "amount": 1500000,
    }
    notif = {
        "notification_id": "not-1",
        "event_id": "evt-1",
        "registration_id": "reg-1",
        "recipient": "sv01@demo.example",
        "channel": "mock",
        "content": "SV001 THHT01 2026-1",
        "status": "SIMULATED",
    }
    hub_logs = [
        {"event_id": "evt-1", "target": "lms", "status": "SUCCESS"},
        {"event_id": "evt-1", "target": "finance", "status": "SUCCESS"},
        {"event_id": "evt-1", "target": "notification", "status": "SUCCESS"},
    ]

    p2p_report = reconcile_records(
        profile="p2p_3app",
        registrations=[reg],
        enrollments=[enroll],
        invoices=[invoice],
    )
    assert p2p_report["summary"]["matched_registrations"] == 1
    assert p2p_report["summary"]["mismatched_registrations"] == 0

    hub_report = reconcile_records(
        profile="hub_4app",
        registrations=[reg],
        enrollments=[enroll],
        invoices=[invoice],
        notifications=[notif],
        hub_logs=hub_logs,
    )
    assert hub_report["summary"]["matched_registrations"] == 1
    assert hub_report["summary"]["mismatched_registrations"] == 0


def test_reconcile_records_detects_missing_and_orphan_records() -> None:
    reg = {
        "registration_id": "reg-1",
        "event_id": "evt-1",
        "student_id": "SV001",
        "course_code": "THHT01",
        "semester": "2026-1",
        "integration_status": "PARTIAL",
    }
    enroll = {
        "enrollment_id": "enr-1",
        "event_id": "evt-1",
        "registration_id": "reg-1",
        "learner_code": "SV001",
        "class_id": "THHT01",
        "semester": "2026-1",
    }
    orphan_invoice = {
        "invoice_id": "inv-orphan",
        "event_id": "evt-orphan",
        "registration_id": "reg-orphan",
        "payer_id": "SV002",
        "course_ref": "THHT02",
        "credits": 3,
        "semester": "2026-1",
        "unit_price": 500000,
        "amount": 1500000,
    }

    report = reconcile_records(
        profile="p2p_3app",
        registrations=[reg],
        enrollments=[enroll],
        invoices=[orphan_invoice],
    )
    assert report["summary"]["mismatched_registrations"] == 1
    assert report["summary"]["orphan_event_ids"]["finance"] == ["evt-orphan"]
    assert "Thiếu hóa đơn Finance theo event_id" in report["comparisons"][0]["discrepancies"]
