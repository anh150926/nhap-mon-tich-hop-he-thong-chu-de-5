from concurrent.futures import ThreadPoolExecutor
import threading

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
    with TestClient(create_app(db_path=str(tmp_path / "test_lms.db"))) as client:
        res = client.get("/health")
        assert res.status_code == 200
        assert res.json() == {"status": "ok", "service": "lms"}


def test_create_and_idempotency(tmp_path):
    with TestClient(create_app(db_path=str(tmp_path / "test_lms.db"))) as client:
        res1 = client.post("/enrollments", json=sample_payload())
        assert res1.status_code == 201
        body1 = res1.json()
        assert body1["status"] == "ENROLLED"
        assert body1["enrollment_id"]

        res2 = client.post("/enrollments", json=sample_payload())
        assert res2.status_code == 200
        assert res2.json()["enrollment_id"] == body1["enrollment_id"]

        res_list = client.get("/enrollments", params={"event_id": "evt-001"})
        assert res_list.status_code == 200
        assert len(res_list.json()["items"]) == 1


def test_concurrent_32_identical_requests(tmp_path):
    db_file = tmp_path / "test_lms_concurrent.db"
    payload = sample_payload(event_id="evt-race-32", registration_id="reg-race-32")
    total_requests = 32
    barrier = threading.Barrier(16)

    with TestClient(create_app(db_path=str(db_file))) as client:
        def send_once(idx: int):
            if idx < 16:
                barrier.wait()
            return client.post("/enrollments", json=payload)

        with ThreadPoolExecutor(max_workers=16) as executor:
            responses = list(executor.map(send_once, range(total_requests)))

        status_codes = [r.status_code for r in responses]
        assert status_codes.count(201) == 1
        assert status_codes.count(200) == total_requests - 1
        assert all(code in (200, 201) for code in status_codes)

        enrollment_ids = {r.json()["enrollment_id"] for r in responses}
        assert len(enrollment_ids) == 1

        res_list = client.get("/enrollments", params={"event_id": "evt-race-32"})
        assert res_list.status_code == 200
        assert len(res_list.json()["items"]) == 1

    # Xác nhận connection SQLite đã đóng rõ ràng (xóa được file DB trên Windows)
    db_file.unlink()
    assert not db_file.exists()


def test_conflict_cases(tmp_path):
    with TestClient(create_app(db_path=str(tmp_path / "test_lms.db"))) as client:
        client.post("/enrollments", json=sample_payload())

        res_diff_payload = client.post(
            "/enrollments", json=sample_payload(class_id="THHT02")
        )
        assert res_diff_payload.status_code == 409
        assert res_diff_payload.json()["error"]["code"] == "EVENT_CONFLICT"

        res_diff_event = client.post(
            "/enrollments",
            json=sample_payload(event_id="evt-002", registration_id="reg-001"),
        )
        assert res_diff_event.status_code == 409
        assert res_diff_event.json()["error"]["code"] == "EVENT_CONFLICT"


def test_validation_error(tmp_path):
    with TestClient(create_app(db_path=str(tmp_path / "test_lms.db"))) as client:
        res = client.post("/enrollments", json={"event_id": "evt-003"})
        assert res.status_code == 422
        assert res.json()["error"]["code"] == "VALIDATION_ERROR"