"""Academic contract, persistence, duplicates and concurrent submissions (ACA01)."""
from concurrent.futures import ThreadPoolExecutor
from uuid import UUID

import pytest
from fastapi.testclient import TestClient

from common.config import load_settings
from services.academic.app import create_app
from services.academic.repository import list_records

REQUEST = {"student_id": "SV001", "course_code": "THHT01", "semester": "2026-1"}


def completed(event):
    return dict(integration_status="SUCCESS", deliveries=[
        dict(target=target, status="SUCCESS", http_status=201, error=None, duration_ms=1)
        for target in ("lms", "finance")])


@pytest.fixture
def client(tmp_path):
    with TestClient(create_app(db_path=tmp_path / "academic.db", settings=load_settings({}), dispatcher=completed)) as client:
        yield client


def test_health_seed_and_canonical_event(client):
    assert client.get("/health").json() == {"status": "ok", "service": "academic", "arch": "P2P"}
    response = client.post("/registrations", json=REQUEST)
    assert response.status_code == 201
    body = response.json()
    assert UUID(body["event_id"]) != UUID(body["registration_id"])
    record = client.get("/registrations", params={"registration_id": body["registration_id"]}).json()["items"][0]
    payload = record["event"]["payload"]
    assert payload["credits"] == 3 and payload["student_name"] == "Sinh viên giả lập 01"
    assert payload["notification_recipient"] == "sv01@demo.example"
    assert "amount" not in payload and "unit_price" not in payload
    assert record["integration_status"] == "SUCCESS"
    assert client.get("/registrations", params={"event_id": body["event_id"]}).json()["items"] == [record]
    assert client.get("/registrations", params={"event_id": "unknown"}).json()["items"] == []


@pytest.mark.parametrize("changes", [
    {"student_id": "UNKNOWN"}, {"course_code": "UNKNOWN"}, {"semester": "2025-1"},
    {"student_id": " "}, {"credits": 100}, {"amount": 1}, {"student_id": 123},
])
def test_invalid_input_has_no_saved_registration(client, changes):
    response = client.post("/registrations", json={**REQUEST, **changes})
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"
    assert client.get("/registrations").json()["items"] == []


def test_malformed_json_and_missing_fields(client):
    assert client.post("/registrations", content="{bad", headers={"Content-Type": "application/json"}).status_code == 422
    assert client.post("/registrations", json={}).status_code == 422


def test_duplicate_is_not_dispatched_again_and_keeps_ids(tmp_path):
    events = []
    def dispatch(event):
        events.append(event)
        pending = list_records(tmp_path / "academic.db", event_id=event["event_id"])[0]
        assert pending["integration_status"] == "PENDING"
        return completed(event)
    with TestClient(create_app(db_path=tmp_path / "academic.db", settings=load_settings({}), dispatcher=dispatch)) as client:
        first = client.post("/registrations", json=REQUEST).json()
        second = client.post("/registrations", json={**REQUEST, "student_id": " SV001 "})
        assert second.status_code == 409 and len(events) == 1
        assert second.json()["error"]["code"] == "REGISTRATION_EXISTS"
        assert second.json()["event_id"] == first["event_id"]
        assert len(client.get("/registrations").json()["items"]) == 1
        assert client.post("/registrations", json={**REQUEST, "semester": "2026-2"}).status_code == 201


def test_concurrent_duplicate_dispatches_once(tmp_path):
    events = []
    def dispatch(event):
        events.append(event)
        return completed(event)
    with TestClient(create_app(db_path=tmp_path / "academic.db", settings=load_settings({}), dispatcher=dispatch)) as client:
        with ThreadPoolExecutor(max_workers=4) as executor:
            codes = list(executor.map(lambda _: client.post("/registrations", json=REQUEST).status_code, range(4)))
        assert sorted(codes) == [201, 409, 409, 409] and len(events) == 1


@pytest.mark.parametrize("state, http_status", [("PARTIAL", 200), ("FAILED", 502)])
def test_partial_and_failed_keep_record(tmp_path, state, http_status):
    def dispatch(event):
        return dict(integration_status=state, deliveries=[])
    with TestClient(create_app(db_path=tmp_path / "academic.db", settings=load_settings({}), dispatcher=dispatch)) as client:
        response = client.post("/registrations", json=REQUEST)
        assert response.status_code == http_status
        assert client.get("/registrations").json()["items"][0]["integration_status"] == state
        assert client.post("/registrations", json=REQUEST).status_code == 409


def test_unexpected_adapter_failure_keeps_record_without_leaking_stack(tmp_path):
    def broken(event):
        raise RuntimeError("internal debug details")
    with TestClient(create_app(db_path=tmp_path / "academic.db", settings=load_settings({}), dispatcher=broken)) as client:
        response = client.post("/registrations", json=REQUEST)
        assert response.status_code == 502
        assert response.json()["deliveries"][0]["error"] == "DISPATCH_ERROR"
        assert "internal debug" not in response.text
        assert client.get("/registrations").json()["items"][0]["integration_status"] == "FAILED"


def test_restart_preserves_saved_ids(tmp_path):
    path = tmp_path / "academic.db"
    with TestClient(create_app(db_path=path, settings=load_settings({}), dispatcher=completed)) as client:
        result = client.post("/registrations", json=REQUEST).json()
    with TestClient(create_app(db_path=path, settings=load_settings({}), dispatcher=completed)) as client:
        assert client.get("/registrations").json()["items"][0]["event_id"] == result["event_id"]
        assert client.post("/registrations", json=REQUEST).status_code == 409
