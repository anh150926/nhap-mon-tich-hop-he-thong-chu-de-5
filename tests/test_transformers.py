"""Kiểm thử đơn vị cho mapper, router và API Integration Hub — TV2 (MAP01, HUB01, EXTH).

Bao phủ: ánh xạ LMS/Finance/Notification không tính học phí, validation strict (credits,
notification_recipient, event_type), kiểm tra ACK đích (INVALID_RESPONSE),
xử lý lỗi từng đích (4xx/5xx, TIMEOUT, CONNECTION_ERROR), kiểm tra route baseline
và bật/tắt đích Notification theo ENABLE_NOTIFICATION.
"""

import httpx
import pytest
from fastapi.testclient import TestClient

import hub.app as hub_app_module
from hub.app import create_app
from hub.router import load_routes, route_registration_event
from hub.transformers import (
    map_finance_payload,
    map_lms_payload,
    map_notification_payload,
)

client = TestClient(create_app())


@pytest.fixture(autouse=True)
def isolated_router_environment(tmp_path, monkeypatch):
    """Mock-transport unit tests must not write into a user's demo profile."""
    monkeypatch.setenv("HUB_LOG_DB_PATH", str(tmp_path / "hub_logs.db"))
    monkeypatch.setenv("ENABLE_NOTIFICATION", "0")
    monkeypatch.setenv("HUB_TARGET_TIMEOUT", "2")
    for name, port in (("LMS", 8002), ("FINANCE", 8003), ("NOTIFICATION", 8004)):
        monkeypatch.setenv(f"{name}_URL", f"http://127.0.0.1:{port}")
        monkeypatch.setenv(f"{name}_BASE_URL", f"http://127.0.0.1:{port}")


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


def valid_lms_ack(event: dict) -> dict:
    return {
        "enrollment_id": "enr-001",
        "event_id": event["event_id"],
        "registration_id": event["registration_id"],
        "status": "ENROLLED",
    }


def valid_finance_ack(event: dict) -> dict:
    return {
        "invoice_id": "inv-001",
        "event_id": event["event_id"],
        "registration_id": event["registration_id"],
        "unit_price": 500000,
        "amount": 1500000,
        "currency": "VND",
        "status": "CREATED",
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


@pytest.mark.parametrize("status_code", [201, 200])
def test_router_valid_ack_new_and_duplicate_returns_success(status_code):
    event = sample_event()

    def mock_handler(request: httpx.Request) -> httpx.Response:
        if "8002" in str(request.url):
            return httpx.Response(status_code, json=valid_lms_ack(event))
        return httpx.Response(status_code, json=valid_finance_ack(event))

    mock_client = httpx.Client(transport=httpx.MockTransport(mock_handler))
    body = route_registration_event(event, http_client=mock_client)

    assert body["integration_status"] == "SUCCESS"
    assert [d["status"] for d in body["deliveries"]] == ["SUCCESS", "SUCCESS"]
    assert all(d["error"] is None for d in body["deliveries"])
    assert all(d["http_status"] == status_code for d in body["deliveries"])


@pytest.mark.parametrize(
    "bad_response",
    [
        httpx.Response(201, json={"ok": True}),
        httpx.Response(201, json=["not", "an", "object"]),
        httpx.Response(200, text="<html><body>OK</body></html>"),
        httpx.Response(
            201,
            json={
                "enrollment_id": "enr-001",
                "event_id": "wrong-evt",
                "registration_id": "b8d781a7-2000-4000-8000-000000000001",
                "status": "ENROLLED",
            },
        ),
        httpx.Response(
            201,
            json={
                "enrollment_id": "enr-001",
                "event_id": "b8d781a7-1000-4000-8000-000000000001",
                "registration_id": "wrong-reg",
                "status": "ENROLLED",
            },
        ),
        httpx.Response(
            201,
            json={
                "enrollment_id": "   ",
                "event_id": "b8d781a7-1000-4000-8000-000000000001",
                "registration_id": "b8d781a7-2000-4000-8000-000000000001",
                "status": "ENROLLED",
            },
        ),
        httpx.Response(
            201,
            json={
                "enrollment_id": "enr-001",
                "event_id": "b8d781a7-1000-4000-8000-000000000001",
                "registration_id": "b8d781a7-2000-4000-8000-000000000001",
                "status": "CREATED",
            },
        ),
    ],
)
def test_router_invalid_2xx_ack_marked_invalid_response_and_still_calls_next_target(bad_response):
    event = sample_event()

    def mock_handler(request: httpx.Request) -> httpx.Response:
        if "8002" in str(request.url):
            return bad_response
        return httpx.Response(201, json=valid_finance_ack(event))

    mock_client = httpx.Client(transport=httpx.MockTransport(mock_handler))
    body = route_registration_event(event, http_client=mock_client)

    assert body["integration_status"] == "PARTIAL"
    assert body["deliveries"][0]["target"] == "lms"
    assert body["deliveries"][0]["status"] == "FAILED"
    assert body["deliveries"][0]["http_status"] == bad_response.status_code
    assert body["deliveries"][0]["error"] == "INVALID_RESPONSE"
    assert body["deliveries"][1]["target"] == "finance"
    assert body["deliveries"][1]["status"] == "SUCCESS"


def test_router_all_targets_fail_returns_failed_and_api_502(monkeypatch):
    event = sample_event()

    def mock_handler(request: httpx.Request) -> httpx.Response:
        if "8002" in str(request.url):
            raise httpx.ReadTimeout("LMS timed out")
        return httpx.Response(
            422,
            json={"error": {"code": "PRICE_NOT_FOUND", "message": "Thiếu đơn giá"}},
        )

    mock_client = httpx.Client(transport=httpx.MockTransport(mock_handler))
    body = route_registration_event(event, http_client=mock_client)

    assert body["integration_status"] == "FAILED"
    assert body["deliveries"][0]["error"] == "TIMEOUT"
    assert body["deliveries"][0]["http_status"] is None
    assert body["deliveries"][1]["error"] == "PRICE_NOT_FOUND"
    assert body["deliveries"][1]["http_status"] == 422

    monkeypatch.setattr(hub_app_module, "route_registration_event", lambda _: body)
    res = client.post("/events/register", json=event)
    assert res.status_code == 502
    assert res.json()["integration_status"] == "FAILED"


def test_router_partial_failure_does_not_stop_other_targets():
    event = sample_event()

    def mock_handler(request: httpx.Request) -> httpx.Response:
        if "8002" in str(request.url):
            return httpx.Response(201, json=valid_lms_ack(event))
        raise httpx.ConnectError("Finance is down")

    mock_client = httpx.Client(transport=httpx.MockTransport(mock_handler))
    body = route_registration_event(event, http_client=mock_client)

    assert body["integration_status"] == "PARTIAL"
    assert len(body["deliveries"]) == 2
    assert body["deliveries"][0]["target"] == "lms"
    assert body["deliveries"][0]["status"] == "SUCCESS"
    assert body["deliveries"][1]["target"] == "finance"
    assert body["deliveries"][1]["status"] == "FAILED"
    assert body["deliveries"][1]["http_status"] is None
    assert body["deliveries"][1]["error"] == "CONNECTION_ERROR"


def test_router_rejects_missing_baseline_route_config(tmp_path):
    bad_routes = tmp_path / "routes.json"
    bad_routes.write_text(
        '{"routes": {"COURSE_REGISTERED": [{"target": "lms", "endpoint": "/enrollments", "mapper": "map_lms_payload", "enabled": true}]}}',
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="finance"):
        load_routes("COURSE_REGISTERED", routes_path=bad_routes)


@pytest.mark.parametrize("bad_credits", [True, False, "3", 3.5, 3.0, 0, -2, None])
def test_hub_rejects_invalid_credits_before_calling_targets(monkeypatch, bad_credits):
    called = False

    def spy_route(*args, **kwargs):
        nonlocal called
        called = True
        return {}

    monkeypatch.setattr(hub_app_module, "route_registration_event", spy_route)

    bad_event = sample_event()
    bad_event["payload"]["credits"] = bad_credits
    res = client.post("/events/register", json=bad_event)

    assert res.status_code == 422
    assert res.json()["error"]["code"] == "VALIDATION_ERROR"
    assert called is False


@pytest.mark.parametrize("bad_recipient", [None, "", "   "])
def test_hub_requires_non_empty_notification_recipient(monkeypatch, bad_recipient):
    called = False

    def spy_route(*args, **kwargs):
        nonlocal called
        called = True
        return {}

    monkeypatch.setattr(hub_app_module, "route_registration_event", spy_route)

    bad_event = sample_event()
    if bad_recipient is None:
        del bad_event["payload"]["notification_recipient"]
    else:
        bad_event["payload"]["notification_recipient"] = bad_recipient

    res = client.post("/events/register", json=bad_event)

    assert res.status_code == 422
    assert res.json()["error"]["code"] == "VALIDATION_ERROR"
    assert called is False


def test_hub_health_and_validation():
    assert client.get("/health").status_code == 200

    bad_event = sample_event()
    bad_event["event_type"] = "UNKNOWN_EVENT"
    res = client.post("/events/register", json=bad_event)
    assert res.status_code == 422
    assert res.json()["error"]["code"] == "VALIDATION_ERROR"


def test_map_notification_payload():
    res = map_notification_payload(sample_event())
    assert res["event_id"] == "b8d781a7-1000-4000-8000-000000000001"
    assert res["registration_id"] == "b8d781a7-2000-4000-8000-000000000001"
    assert res["recipient"] == "sv01@demo.example"
    assert res["channel"] == "mock"
    assert "Sinh viên giả lập 01" in res["content"]
    assert "SV001" in res["content"]
    assert "THHT01" in res["content"]
    assert "2026-1" in res["content"]


def test_load_routes_toggles_notification_by_env(monkeypatch):
    monkeypatch.setenv("ENABLE_NOTIFICATION", "0")
    assert [r["target"] for r in load_routes("COURSE_REGISTERED")] == ["lms", "finance"]

    monkeypatch.setenv("ENABLE_NOTIFICATION", "1")
    assert [r["target"] for r in load_routes("COURSE_REGISTERED")] == [
        "lms",
        "finance",
        "notification",
    ]


def test_router_4app_with_notification_returns_success(monkeypatch):
    monkeypatch.setenv("ENABLE_NOTIFICATION", "1")
    event = sample_event()

    def mock_handler(request: httpx.Request) -> httpx.Response:
        url = str(request.url)
        if "8002" in url:
            return httpx.Response(201, json=valid_lms_ack(event))
        if "8003" in url:
            return httpx.Response(201, json=valid_finance_ack(event))
        return httpx.Response(
            201,
            json={
                "notification_id": "noti-001",
                "event_id": event["event_id"],
                "registration_id": event["registration_id"],
                "recipient": "sv01@demo.example",
                "channel": "mock",
                "content": "ok",
                "status": "SIMULATED",
                "created_at": "2026-12-03T09:00:00+07:00",
            },
        )

    mock_client = httpx.Client(transport=httpx.MockTransport(mock_handler))
    body = route_registration_event(event, http_client=mock_client)

    assert body["integration_status"] == "SUCCESS"
    assert [d["target"] for d in body["deliveries"]] == ["lms", "finance", "notification"]
    assert [d["status"] for d in body["deliveries"]] == ["SUCCESS", "SUCCESS", "SUCCESS"]
