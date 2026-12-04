"""Unit and HTTP API checks for the mock Notification service (TV3 / NOT01)."""
from __future__ import annotations

from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

from fastapi.testclient import TestClient

from services.notification.app import create_app


def _payload(**updates: object) -> dict[str, object]:
    body: dict[str, object] = {
        "event_id": "evt-notify-001",
        "registration_id": "reg-notify-001",
        "recipient": "sv01@demo.example",
        "channel": "mock",
        "content": "Đã ghi nhận yêu cầu đăng ký THHT01, kỳ 2026-1.",
    }
    body.update(updates)
    return body


def test_health_and_create_simulated_notification(tmp_path: Path) -> None:
    with TestClient(create_app(str(tmp_path / "notification.db"))) as client:
        assert client.get("/health").json() == {"status": "ok", "service": "notification"}

        response = client.post("/notify", json=_payload())
        assert response.status_code == 201
        body = response.json()
        assert body["status"] == "SIMULATED"
        assert body["recipient"] == "sv01@demo.example"
        assert body["channel"] == "mock"
        assert body["event_id"] == "evt-notify-001"
        assert body["registration_id"] == "reg-notify-001"
        assert body["notification_id"]


def test_duplicate_returns_original_and_does_not_add_row(tmp_path: Path) -> None:
    with TestClient(create_app(str(tmp_path / "notification.db"))) as client:
        first = client.post("/notify", json=_payload())
        duplicate = client.post("/notify", json=_payload())
        assert first.status_code == 201
        assert duplicate.status_code == 200
        assert duplicate.json() == first.json()
        assert len(client.get("/notifications").json()["items"]) == 1


def test_same_event_with_different_content_conflicts(tmp_path: Path) -> None:
    with TestClient(create_app(str(tmp_path / "notification.db"))) as client:
        assert client.post("/notify", json=_payload()).status_code == 201
        response = client.post("/notify", json=_payload(content="Nội dung khác"))
        assert response.status_code == 409
        assert response.json()["error"]["code"] == "EVENT_CONFLICT"


def test_validation_rejects_non_mock_channel_and_extra_fields(tmp_path: Path) -> None:
    with TestClient(create_app(str(tmp_path / "notification.db"))) as client:
        assert client.post("/notify", json=_payload(channel="email")).status_code == 422
        assert client.post("/notify", json=_payload(amount=100)).status_code == 422
        assert client.post("/notify", json=_payload(recipient="   ")).status_code == 422
        assert client.get("/notifications").json()["items"] == []


def test_list_filters_by_event_and_registration_and_survives_restart(tmp_path: Path) -> None:
    db_path = str(tmp_path / "notification.db")
    with TestClient(create_app(db_path)) as client:
        client.post("/notify", json=_payload())
        client.post("/notify", json=_payload(event_id="evt-other", registration_id="reg-other"))

        assert len(client.get("/notifications", params={"event_id": "evt-notify-001"}).json()["items"]) == 1
        assert len(client.get("/notifications", params={"registration_id": "reg-other"}).json()["items"]) == 1

        with TestClient(create_app(db_path)) as restarted:
            assert len(restarted.get("/notifications").json()["items"]) == 2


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
