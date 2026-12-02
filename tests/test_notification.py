"""NOT01 service and persistence checks."""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor

from fastapi.testclient import TestClient

from services.notification.app import create_app


def payload(**changes):
    return {
        "event_id": "notification-event-1",
        "registration_id": "notification-registration-1",
        "recipient": "sv01@demo.example",
        "channel": "mock",
        "content": "Da ghi nhan yeu cau dang ky",
        **changes,
    }


def test_health_create_replay_filter_and_conflicts(tmp_path):
    db = tmp_path / "notification.db"
    with TestClient(create_app(str(db))) as client:
        assert client.get("/health").json() == {"status": "ok", "service": "notification"}
        created = client.post("/notify", json=payload())
        replay = client.post("/notify", json=payload())
        assert created.status_code == 201
        assert created.json()["status"] == "SIMULATED"
        assert replay.status_code == 200
        assert replay.json() == created.json()
        assert len(client.get("/notifications").json()["items"]) == 1
        assert len(client.get("/notifications", params={"registration_id": "notification-registration-1"}).json()["items"]) == 1

        changed_event = client.post("/notify", json=payload(content="Changed"))
        reused_registration = client.post("/notify", json=payload(event_id="notification-event-2"))
        assert changed_event.status_code == reused_registration.status_code == 409
        assert changed_event.json()["error"]["code"] == "EVENT_CONFLICT"
        assert reused_registration.json()["error"]["code"] == "EVENT_CONFLICT"
        assert len(client.get("/notifications").json()["items"]) == 1


def test_notification_only_accepts_mock_channel(tmp_path):
    with TestClient(create_app(str(tmp_path / "notification.db"))) as client:
        response = client.post("/notify", json=payload(channel="email"))
        assert response.status_code == 422
        assert response.json()["error"]["code"] == "VALIDATION_ERROR"
        assert client.get("/notifications").json()["items"] == []


def test_concurrent_duplicate_notifications_create_one_record(tmp_path):
    app = create_app(str(tmp_path / "notification.db"))
    body = payload()

    def post_once(_):
        with TestClient(app) as client:
            response = client.post("/notify", json=body)
            return response.status_code, response.json()

    with ThreadPoolExecutor(max_workers=8) as pool:
        responses = list(pool.map(post_once, range(8)))

    assert sorted(status for status, _ in responses) == [200] * 7 + [201]
    assert len({record["notification_id"] for _, record in responses}) == 1
    with TestClient(app) as client:
        assert len(client.get("/notifications").json()["items"]) == 1
