"""CLI01 isolated Hub-client tests; not full E2EH acceptance."""
from copy import deepcopy
import json
import os
from pathlib import Path
import subprocess
import sys
import pytest
from fastapi.testclient import TestClient
from common.config import load_settings
from services.academic import hub_client
from services.academic.app import create_app

@pytest.fixture
def event():
    return json.loads((Path(__file__).resolve().parents[1] / "data/examples/academic_event.json").read_text(encoding="utf-8"))


def reply(status="SUCCESS", code=201, error=None, body=None):
    return dict(status=status, http_status=code, error=error, duration_ms=1, body=body)


def hub_body(event, state="SUCCESS"):
    return dict(event_id=event["event_id"], registration_id=event["registration_id"], integration_status=state,
        deliveries=[dict(target=target, status="SUCCESS" if success else "FAILED",
                         http_status=201 if success else None, error=None if success else "CONNECTION_ERROR", duration_ms=1)
                    for target, success in (("lms", state != "FAILED"), ("finance", state == "SUCCESS"))])


@pytest.mark.parametrize("state, code, expected_http", [("SUCCESS", 200, 201), ("PARTIAL", 200, 200), ("FAILED", 502, 502)])
def test_hub_client_sends_one_unchanged_event_and_keeps_result(monkeypatch, event, state, code, expected_http):
    calls = []
    body = hub_body(event, state)
    def post(url, payload, timeout):
        calls.append((url, payload, timeout))
        return reply(code=code, body=body)
    monkeypatch.setattr(hub_client, "post_json", post)
    result = hub_client.send_registration_event(event, load_settings({"ARCH": "HUB"}))
    assert calls == [("http://127.0.0.1:8000/events/register", event, 8)]
    assert result["deliveries"] == body["deliveries"] and result["http_status"] == expected_http


@pytest.mark.parametrize("error", ["TIMEOUT", "CONNECTION_ERROR"])
def test_unreachable_hub_is_503_failed_and_persisted(monkeypatch, tmp_path, error):
    monkeypatch.setattr(hub_client, "post_json", lambda *args: reply("FAILED", None, error))
    with TestClient(create_app(db_path=tmp_path / "academic.db", settings=load_settings({"ARCH": "HUB"}))) as client:
        response = client.post("/registrations", json={"student_id": "SV001", "course_code": "THHT01", "semester": "2026-1"})
        assert response.status_code == 503 and response.json()["integration_status"] == "FAILED"
        assert response.json()["deliveries"] == [dict(target="hub", status="FAILED", http_status=None, error=error, duration_ms=1)]
        assert client.get("/registrations").json()["items"][0]["integration_status"] == "FAILED"


@pytest.mark.parametrize("mutation", ["ids", "empty_deliveries", "contradiction", "duplicate_target", "bad_duration", "non_dict", "bad_target"])
def test_malformed_hub_result_never_becomes_success(monkeypatch, event, mutation):
    body = deepcopy(hub_body(event))
    if mutation == "ids": body["event_id"] = "wrong-id"
    if mutation == "empty_deliveries": body["deliveries"] = []
    if mutation == "contradiction": body["integration_status"] = "PARTIAL"
    if mutation == "duplicate_target": body["deliveries"][1]["target"] = "lms"
    if mutation == "bad_duration": body["deliveries"][0]["duration_ms"] = -1
    if mutation == "non_dict": body = []
    if mutation == "bad_target": body["deliveries"][0]["target"] = []
    monkeypatch.setattr(hub_client, "post_json", lambda *args: reply(code=200, body=body))
    result = hub_client.send_registration_event(event, load_settings({"ARCH": "HUB"}))
    assert result["http_status"] == 502 and result["integration_status"] == "FAILED"
    assert result["deliveries"][0]["target"] == "hub"


def test_hub_owns_target_extensions_without_academic_changes(monkeypatch, event):
    body = hub_body(event)
    # A synthetic response tests client independence; this does not implement EXTH.
    body["deliveries"].append(dict(target="notification", status="SUCCESS", http_status=201, error=None, duration_ms=1))
    monkeypatch.setattr(hub_client, "post_json", lambda *args: reply(code=200, body=body))
    settings = load_settings({"ARCH": "HUB", "ENABLE_NOTIFICATION": "0"})
    result = hub_client.send_registration_event(event, settings)
    assert result["integration_status"] == "SUCCESS" and len(result["deliveries"]) == 3


@pytest.mark.parametrize("missing", ["http_status", "error", "duration_ms"])
def test_hub_delivery_requires_all_contract_fields(monkeypatch, event, missing):
    body = hub_body(event)
    del body["deliveries"][0][missing]
    monkeypatch.setattr(hub_client, "post_json", lambda *args: reply(code=200, body=body))
    result = hub_client.send_registration_event(event, load_settings({"ARCH": "HUB"}))
    assert result["integration_status"] == "FAILED" and result["http_status"] == 502


def test_hub_app_does_not_import_p2p_even_when_dispatching(tmp_path):
    code = '''
import sys
from fastapi.testclient import TestClient
from common.config import load_settings
from services.academic.app import create_app
from services.academic import hub_client
hub_client.post_json = lambda *args: dict(status="FAILED", http_status=None, error="TIMEOUT", duration_ms=1, body=None)
settings = load_settings({"ARCH":"HUB", "LMS_URL":"invalid"})
with TestClient(create_app(db_path=sys.argv[1], settings=settings)) as client:
    response = client.post("/registrations", json={"student_id":"SV001","course_code":"THHT01","semester":"2026-1"})
    assert response.status_code == 503
assert "services.academic.p2p_client" not in sys.modules
'''
    result = subprocess.run([sys.executable, "-c", code, str(tmp_path / "academic.db")],
                            cwd=Path(__file__).resolve().parents[1], env={**os.environ, "ARCH":"HUB", "ENABLE_NOTIFICATION":"0"},
                            capture_output=True, text=True, timeout=30)
    assert result.returncode == 0, result.stderr
