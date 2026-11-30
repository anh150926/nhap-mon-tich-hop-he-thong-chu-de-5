"""Real localhost HTTP smoke with real Academic/LMS/Hub and Finance unavailable.

This is NOT the full three-app E2EP/E2EH baseline: Finance is still a TODO.
Ports, databases and process-environment overrides are isolated per test.
"""
from contextlib import contextmanager
import socket
import threading
import time

import pytest
import requests
import uvicorn

from common.config import load_settings
from hub.app import create_app as create_hub
from services.academic.app import create_app as create_academic
from services.lms.app import create_app as create_lms


@contextmanager
def serve(app):
    listener = socket.socket()
    listener.bind(("127.0.0.1", 0))
    port = listener.getsockname()[1]
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="error", access_log=False))
    thread = threading.Thread(target=lambda: server.run(sockets=[listener]), daemon=True)
    thread.start()
    try:
        deadline = time.monotonic() + 10
        while not server.started:
            if not thread.is_alive() or time.monotonic() >= deadline:
                raise RuntimeError("Test server failed to start")
            time.sleep(.01)
        yield f"http://127.0.0.1:{port}"
    finally:
        server.should_exit = True
        thread.join(timeout=10)
        listener.close()
        if thread.is_alive():
            raise RuntimeError("Test server failed to stop")


@pytest.mark.parametrize("arch", ["P2P", "HUB"])
def test_real_http_partial_registration_and_duplicate(tmp_path, monkeypatch, arch):
    # Reserve a port without a service; Windows may report refusal or connect timeout.
    with socket.socket() as offline_finance:
        offline_finance.bind(("127.0.0.1", 0))
        finance_url = f"http://127.0.0.1:{offline_finance.getsockname()[1]}"
        with serve(create_lms(db_path=str(tmp_path / "lms.db"))) as lms_url:
            monkeypatch.setenv("LMS_BASE_URL", lms_url)
            monkeypatch.setenv("FINANCE_BASE_URL", finance_url)
            with serve(create_hub()) as hub_url:
                settings = load_settings({"ARCH": arch, "LMS_BASE_URL": lms_url,
                                          "FINANCE_BASE_URL": finance_url, "HUB_URL": hub_url})
                with serve(create_academic(db_path=tmp_path / "academic.db", settings=settings)) as academic_url:
                    payload = {"student_id": "SV001", "course_code": "THHT01", "semester": "2026-1"}
                    response = requests.post(f"{academic_url}/registrations", json=payload, timeout=10)
                    assert response.status_code == 200
                    body = response.json()
                    assert body["integration_status"] == "PARTIAL"
                    assert [(d["target"], d["status"]) for d in body["deliveries"]] == [("lms", "SUCCESS"), ("finance", "FAILED")]
                    assert body["deliveries"][1]["error"] in ("CONNECTION_ERROR", "TIMEOUT")
                    assert body["deliveries"][1]["http_status"] is None
                    query = {"event_id": body["event_id"]}
                    enrollment = requests.get(f"{lms_url}/enrollments", params=query, timeout=2).json()["items"]
                    assert len(enrollment) == 1 and enrollment[0]["full_name"] == "Sinh viên giả lập 01"
                    saved = requests.get(f"{academic_url}/registrations", params=query, timeout=2).json()["items"]
                    assert saved[0]["integration_status"] == "PARTIAL"
                    assert requests.post(f"{academic_url}/registrations", json=payload, timeout=2).status_code == 409
                    assert len(requests.get(f"{lms_url}/enrollments", params=query, timeout=2).json()["items"]) == 1
                    if arch == "HUB":
                        logs = requests.get(f"{hub_url}/logs", params=query, timeout=2).json()["items"]
                        assert len(logs) == 2  # TV2's temporary fallback, not LOG01 acceptance.


def test_real_http_unavailable_hub_returns_503_and_keeps_registration(tmp_path):
    with socket.socket() as offline_hub:
        offline_hub.bind(("127.0.0.1", 0))
        settings = load_settings({"ARCH":"HUB", "HUB_URL":f"http://127.0.0.1:{offline_hub.getsockname()[1]}",
                                  "TARGET_TIMEOUT_SECONDS":"0.1", "HUB_TARGET_TIMEOUT":"0.1", "HUB_TIMEOUT_SECONDS":"1.5"})
        with serve(create_academic(db_path=tmp_path / "academic.db", settings=settings)) as url:
            request = {"student_id":"SV001", "course_code":"THHT01", "semester":"2026-1"}
            response = requests.post(f"{url}/registrations", json=request, timeout=5)
            assert response.status_code == 503
            body = response.json()
            assert body["integration_status"] == "FAILED"
            assert len(body["deliveries"]) == 1 and body["deliveries"][0]["target"] == "hub"
            assert body["deliveries"][0]["http_status"] is None
            assert body["deliveries"][0]["error"] in ("TIMEOUT", "CONNECTION_ERROR")
            saved = requests.get(f"{url}/registrations", params={"event_id":body["event_id"]}, timeout=2).json()["items"]
            assert len(saved) == 1 and saved[0]["integration_status"] == "FAILED"
            assert requests.post(f"{url}/registrations", json=request, timeout=2).status_code == 409
