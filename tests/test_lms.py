from fastapi.testclient import TestClient

from services.lms.app import create_app


def sample_payload(
    event_id: str = "evt-001",
    registration_id: str = "reg-001",
    class_id: str = "THHT01",
) -> dict:
    return {
        "event_id": event_id,
        "registration_id": registration_id,
        "learner_code": "SV001",
        "class_id": class_id,
        "full_name": "Sinh viên giả lập 01",
        "semester": "2026-1",
    }


def test_health(tmp_path):
    client = TestClient(create_app(db_path=str(tmp_path / "test_lms.db")))
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json() == {"status": "ok", "service": "lms"}


def test_create_and_idempotency(tmp_path):
    client = TestClient(create_app(db_path=str(tmp_path / "test_lms.db")))

    # 1. Tạo mới -> 201
    res1 = client.post("/enrollments", json=sample_payload())
    assert res1.status_code == 201
    body1 = res1.json()
    assert body1["status"] == "ENROLLED"
    assert body1["enrollment_id"]

    # 2. Gửi lặp cùng event_id & cùng payload -> 200, trả lại đúng bản ghi cũ
    res2 = client.post("/enrollments", json=sample_payload())
    assert res2.status_code == 200
    assert res2.json()["enrollment_id"] == body1["enrollment_id"]

    # 3. Kiểm tra DB chỉ có đúng 1 bản ghi
    res_list = client.get("/enrollments", params={"event_id": "evt-001"})
    assert res_list.status_code == 200
    assert len(res_list.json()["items"]) == 1


def test_conflict_cases(tmp_path):
    client = TestClient(create_app(db_path=str(tmp_path / "test_lms.db")))
    client.post("/enrollments", json=sample_payload())

    # Cùng event_id nhưng khác payload -> 409
    res_diff_payload = client.post(
        "/enrollments", json=sample_payload(class_id="THHT02")
    )
    assert res_diff_payload.status_code == 409
    assert res_diff_payload.json()["error"]["code"] == "EVENT_CONFLICT"

    # Khác event_id nhưng trùng registration_id -> 409
    res_diff_event = client.post(
        "/enrollments",
        json=sample_payload(event_id="evt-002", registration_id="reg-001"),
    )
    assert res_diff_event.status_code == 409
    assert res_diff_event.json()["error"]["code"] == "EVENT_CONFLICT"


def test_validation_error(tmp_path):
    client = TestClient(create_app(db_path=str(tmp_path / "test_lms.db")))
    res = client.post("/enrollments", json={"event_id": "evt-003"})
    assert res.status_code == 422
    assert res.json()["error"]["code"] == "VALIDATION_ERROR"