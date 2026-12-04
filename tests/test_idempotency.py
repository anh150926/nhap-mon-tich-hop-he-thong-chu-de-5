"""DUP01 checks for duplicate deliveries to destination services.

These tests exercise destination APIs with isolated temporary databases. They
do not replay Academic registrations, which the contract rejects with 409.
"""
from __future__ import annotations

from fastapi.testclient import TestClient

from services.finance.app import create_app as create_finance_app
from services.finance.repository import list_records as list_invoices
from services.lms.app import create_app as create_lms_app
from services.notification.app import create_app as create_notification_app


def _lms_payload(**changes: str) -> dict[str, str]:
    payload = {
        "event_id": "dup-lms-event",
        "registration_id": "dup-lms-registration",
        "learner_code": "SV001",
        "class_id": "THHT01",
        "full_name": "Sinh vien demo",
        "semester": "2026-1",
    }
    return {**payload, **changes}


def _finance_payload(**changes: object) -> dict[str, object]:
    payload: dict[str, object] = {
        "event_id": "dup-finance-event",
        "registration_id": "dup-finance-registration",
        "payer_id": "SV001",
        "course_ref": "THHT01",
        "credits": 3,
        "semester": "2026-1",
    }
    return {**payload, **changes}


def test_lms_replay_returns_existing_enrollment_and_conflicts_do_not_insert(tmp_path):
    with TestClient(create_lms_app(db_path=str(tmp_path / "lms.db"))) as client:
        payload = _lms_payload()

        created = client.post("/enrollments", json=payload)
        replay = client.post("/enrollments", json=payload)
        assert created.status_code == 201
        assert replay.status_code == 200
        assert replay.json() == created.json()
        assert len(client.get("/enrollments").json()["items"]) == 1

        changed_event = client.post(
            "/enrollments", json=_lms_payload(class_id="THHT02")
        )
        reused_registration = client.post(
            "/enrollments",
            json=_lms_payload(event_id="another-event"),
        )
        assert changed_event.status_code == reused_registration.status_code == 409
        assert changed_event.json()["error"]["code"] == "EVENT_CONFLICT"
        assert reused_registration.json()["error"]["code"] == "EVENT_CONFLICT"
        assert len(client.get("/enrollments").json()["items"]) == 1


def test_finance_replay_returns_existing_invoice_and_conflicts_do_not_insert(tmp_path):
    db_path = str(tmp_path / "finance.db")
    with TestClient(create_finance_app(db_path=db_path)) as client:
        payload = _finance_payload()

        created = client.post("/invoices", json=payload)
        replay = client.post("/invoices", json=payload)
        assert created.status_code == 201
        assert replay.status_code == 200
        assert replay.json() == created.json()
        assert len(list_invoices(db_path)) == 1

        changed_event = client.post(
            "/invoices", json=_finance_payload(credits=4)
        )
        reused_registration = client.post(
            "/invoices",
            json=_finance_payload(event_id="another-event"),
        )
        assert changed_event.status_code == reused_registration.status_code == 409
        assert changed_event.json()["error"]["code"] == "EVENT_CONFLICT"
        assert reused_registration.json()["error"]["code"] == "EVENT_CONFLICT"
        assert len(list_invoices(db_path)) == 1


def test_notification_replay_and_conflict_contract(tmp_path):
    """TC-08 idempotency behavior for the Notification destination API."""
    app = create_notification_app(db_path=str(tmp_path / "notification.db"))
    with TestClient(app) as client:
        payload = {
            "event_id": "dup-notification-event",
            "registration_id": "dup-notification-registration",
            "recipient": "sv01@demo.example",
            "channel": "mock",
            "content": "Da ghi nhan yeu cau dang ky",
        }
        created = client.post("/notify", json=payload)
        replay = client.post("/notify", json=payload)
        assert created.status_code == 201
        assert replay.status_code == 200
        assert replay.json() == created.json()
        assert len(client.get("/notifications").json()["items"]) == 1

        conflict = client.post("/notify", json={**payload, "content": "Changed"})
        assert conflict.status_code == 409
        assert conflict.json()["error"]["code"] == "EVENT_CONFLICT"

        registration_conflict = client.post(
            "/notify", json={**payload, "event_id": "another-event"}
        )
        assert registration_conflict.status_code == 409
        assert registration_conflict.json()["error"]["code"] == "EVENT_CONFLICT"
        assert len(client.get("/notifications").json()["items"]) == 1
