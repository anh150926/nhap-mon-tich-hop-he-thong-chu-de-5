"""P2P01 isolated adapter tests; not full E2EP acceptance."""
import json
from pathlib import Path
import pytest
from common.config import load_settings
from services.academic import p2p_client

@pytest.fixture
def event():
    return json.loads((Path(__file__).resolve().parents[1] / "data/examples/academic_event.json").read_text(encoding="utf-8"))


def reply(status="SUCCESS", code=201, error=None, body=None):
    return dict(status=status, http_status=code, error=error, duration_ms=1, body=body)


@pytest.mark.parametrize("failed_target, state", [(None, "SUCCESS"), ("lms", "PARTIAL"), ("finance", "PARTIAL"), ("both", "FAILED")])
def test_p2p_maps_independently_and_continues_after_failure(monkeypatch, event, failed_target, state):
    calls = []
    def post(url, payload, timeout):
        calls.append((url, payload, timeout))
        target = "lms" if url.endswith("/enrollments") else "finance"
        if failed_target in (target, "both"):
            return reply("FAILED", None, "CONNECTION_ERROR")
        body = {key: payload[key] for key in ("event_id", "registration_id")}
        body.update({"enrollment_id": "enrollment", "status": "ENROLLED"} if target == "lms" else {"invoice_id": "invoice", "status": "CREATED"})
        return reply(body=body)
    monkeypatch.setattr(p2p_client, "post_json", post)
    result = p2p_client.dispatch_registration(event, load_settings({}))
    assert result["integration_status"] == state and len(calls) == 2
    assert calls[0][1]["full_name"] == event["payload"]["student_name"]
    assert "student_name" not in calls[0][1]
    assert calls[1][1]["credits"] == 3 and "amount" not in calls[1][1]
    assert all(call[2] == 2 for call in calls)
    assert [d["target"] for d in result["deliveries"]] == ["lms", "finance"]


def test_p2p_rejects_wrong_acknowledgment(monkeypatch, event):
    monkeypatch.setattr(p2p_client, "post_json", lambda *args: reply(body={"ok": True}))
    result = p2p_client.dispatch_registration(event, load_settings({}))
    assert result["integration_status"] == "FAILED"
    assert all(item["error"] == "INVALID_RESPONSE" for item in result["deliveries"])


def test_notification_is_not_prebuilt_before_baseline(event):
    with pytest.raises(ValueError, match="EXTP"):
        p2p_client.dispatch_registration(event, load_settings({"ENABLE_NOTIFICATION": "1"}))


def test_p2p_rejects_blank_record_id_even_with_correct_event_ids(monkeypatch, event):
    def post(url, payload, timeout):
        body = dict(event_id=event["event_id"], registration_id=event["registration_id"])
        body.update({"status":"ENROLLED", "enrollment_id":" "} if url.endswith('/enrollments') else {"status":"CREATED", "invoice_id":" "})
        return reply(body=body)
    monkeypatch.setattr(p2p_client, "post_json", post)
    result = p2p_client.dispatch_registration(event, load_settings({}))
    assert result["integration_status"] == "FAILED"
    assert all(delivery["error"] == "INVALID_RESPONSE" for delivery in result["deliveries"])
