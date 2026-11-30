"""Khung kiểm thử — TV2; MAP01.
TODO: Mapping hai đích, giữ ID, thiếu trường, không tính học phí ở Hub.
Chưa có test function/assertion; không coi việc thu thập 0 ca là đã đạt nghiệp vụ.
"""

import httpx
import pytest
from fastapi.testclient import TestClient

from hub.app import create_app
from hub.router import route_registration_event
from hub.transformers import map_finance_payload, map_lms_payload

client = TestClient(create_app())


def sample_event() -> dict:
    return {
        "event_id": "b8d781a7-1000-4000-8000-000000000001",
        "event_type": "COURSE_REGISTERED",
        "registration_id": "b8d781a7-2000-4000-8000-000000000001",
        "occurred_at": "2026-12-03T09:00:00+07:00",
        "payload": {
            "student_id": "SV001",
            "student_name": "Sinh viên giả lập 01",
            "course_code": "THHT01",
            "credits": 3,
            "semester": "2026-1",
            "notification_recipient": "sv01@demo.example",
        },
    }


def test_map_lms_payload():
    res = map_lms_payload(sample_event())
    assert res == {
        "event_id": "b8d781a7-1000-4000-8000-000000000001",
        "registration_id": "b8d781a7-2000-4000-8000-000000000001",
        "learner_code": "SV001",
        "class_id": "THHT01",
        "full_name": "Sinh viên giả lập 01",
        "semester": "2026-1",
    }


def test_map_finance_payload_no_amount():
    res = map_finance_payload(sample_event())
    assert res == {
        "event_id": "b8d781a7-1000-4000-8000-000000000001",
        "registration_id": "b8d781a7-2000-4000-8000-000000000001",
        "payer_id": "SV001",
        "course_ref": "THHT01",
        "credits": 3,
        "semester": "2026-1",
    }
    assert "amount" not in res
    assert "unit_price" not in res


def test_map_missing_field_raises():
    bad_event = sample_event()
    del bad_event["payload"]["student_name"]
    with pytest.raises(ValueError):
        map_lms_payload(bad_event)


def test_router_partial_failure_does_not_stop_other_targets():
    def mock_handler(request: httpx.Request) -> httpx.Response:
        if "8002" in str(request.url):
            return httpx.Response(201, json={"status": "ENROLLED"})
        raise httpx.ConnectError("Finance is down")

    mock_client = httpx.Client(transport=httpx.MockTransport(mock_handler))
    body = route_registration_event(sample_event(), http_client=mock_client)

    assert body["integration_status"] == "PARTIAL"
    assert len(body["deliveries"]) == 2
    assert body["deliveries"][0]["target"] == "lms"
    assert body["deliveries"][0]["status"] == "SUCCESS"
    assert body["deliveries"][1]["target"] == "finance"
    assert body["deliveries"][1]["status"] == "FAILED"
    assert body["deliveries"][1]["error"] == "CONNECTION_ERROR"


def test_hub_health_and_validation():
    assert client.get("/health").status_code == 200

    bad_event = sample_event()
    bad_event["event_type"] = "UNKNOWN_EVENT"
    res = client.post("/events/register", json=bad_event)
    assert res.status_code == 422
    assert res.json()["error"]["code"] == "VALIDATION_ERROR"