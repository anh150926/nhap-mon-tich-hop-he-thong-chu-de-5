"""TV2/FAILH (TC-05 & TC-07): Kiểm thử chịu lỗi trên cụm Hub 4-app thật.

- TC-05: Dừng Hub (SPOF) -> Academic trả 503/FAILED trong <= 8s, các đích không tăng bản ghi,
  ghi nhận không gọi được /logs khi Hub dừng, bật lại Hub xác nhận không tự gửi bù.
- TC-07: Dừng Finance -> Academic trả 200/PARTIAL, LMS & Notification SUCCESS, Finance FAILED,
  Hub GET /logs ghi đủ 3 bản ghi, bật lại Finance xác nhận không tự rollback và không tự gửi bù.
"""
from __future__ import annotations

from datetime import datetime, timezone
import json
import os
from pathlib import Path
import platform
import signal
import socket
import subprocess
import sys
import time

import httpx

ROOT = Path(__file__).resolve().parents[1]
SERVICES = {
    "hub": ("hub.app:app", False, 0),
    "academic": ("services.academic.app:app", False, 1),
    "lms": ("services.lms.app:app", False, 2),
    "finance": ("services.finance.app:create_app", True, 3),
    "notification": ("services.notification.app:app", False, 4),
}


def _reserve_base_port() -> int:
    for base in range(19000, 59990):
        sockets = []
        try:
            for offset in range(5):
                sock = socket.socket()
                sock.bind(("127.0.0.1", base + offset))
                sockets.append(sock)
            return base
        except OSError:
            pass
        finally:
            for sock in sockets:
                sock.close()
    raise RuntimeError("Không tìm thấy dải 5 cổng trống liên tiếp.")


def _find_service_pid(data: object, service_name: str) -> int | None:
    if isinstance(data, dict):
        if service_name in data and isinstance(data[service_name], dict):
            pid = data[service_name].get("pid")
            if isinstance(pid, int):
                return pid
        if data.get("name") == service_name or data.get("service") == service_name:
            pid = data.get("pid")
            if isinstance(pid, int):
                return pid
        for value in data.values():
            found = _find_service_pid(value, service_name)
            if found is not None:
                return found
    elif isinstance(data, list):
        for item in data:
            found = _find_service_pid(item, service_name)
            if found is not None:
                return found
    return None


def _kill_service(runtime: Path, service_name: str, health_url: str) -> int:
    meta_path = runtime / "run_cluster.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    pid = _find_service_pid(meta, service_name)
    assert pid is not None, f"Không tìm thấy PID của {service_name} trong {meta_path}: {meta}"

    if os.name == "nt":
        subprocess.run(
            ["taskkill", "/PID", str(pid), "/T", "/F"],
            capture_output=True,
            text=True,
            timeout=10,
        )
    else:
        os.kill(pid, signal.SIGTERM)

    deadline = time.monotonic() + 8.0
    while time.monotonic() < deadline:
        try:
            httpx.get(health_url, timeout=0.5, trust_env=False)
            time.sleep(0.2)
        except httpx.HTTPError:
            return pid
    raise AssertionError(f"Service {service_name} (PID {pid}) vẫn đang phản hồi sau khi dừng.")


def _restart_service(runtime: Path, base_port: int, service_name: str) -> subprocess.Popen:
    module, factory, offset = SERVICES[service_name]
    port = base_port + offset
    env = os.environ.copy()
    env.update(
        ARCH="HUB",
        ENABLE_NOTIFICATION="1",
        DEMO_PROFILE="hub_4app",
        PYTHONIOENCODING="utf-8",
        PYTHONUTF8="1",
        DEMO_DATA_DIR=str(runtime),
        RUNTIME_DIR=str(runtime),
        SEED_FILE=str(ROOT / "data" / "seed_data.json"),
        ACADEMIC_DB_PATH=str(runtime / "academic.db"),
        LMS_DB_PATH=str(runtime / "lms.db"),
        FINANCE_DB_PATH=str(runtime / "finance.db"),
        HUB_LOG_DB_PATH=str(runtime / "hub_logs.db"),
        NOTIFICATION_DB_PATH=str(runtime / "notification.db"),
    )
    for name, (_, _, svc_offset) in SERVICES.items():
        svc_url = f"http://127.0.0.1:{base_port + svc_offset}"
        env[f"{name.upper()}_URL"] = env[f"{name.upper()}_BASE_URL"] = svc_url

    cmd = (
        [sys.executable, "-m", "uvicorn", module]
        + (["--factory"] if factory else [])
        + ["--host", "127.0.0.1", "--port", str(port)]
    )
    log_path = runtime / f"{service_name}_restart.log"
    log_file = log_path.open("ab")
    kwargs: dict[str, object] = {"cwd": ROOT, "env": env, "stdout": log_file, "stderr": subprocess.STDOUT}
    if os.name == "nt":
        kwargs["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.CREATE_NO_WINDOW
    else:
        kwargs["start_new_session"] = True
    proc = subprocess.Popen(cmd, **kwargs)

    health_url = f"http://127.0.0.1:{port}/health"
    deadline = time.monotonic() + 20.0
    while time.monotonic() < deadline and proc.poll() is None:
        try:
            if httpx.get(health_url, timeout=0.5, trust_env=False).status_code == 200:
                return proc
        except httpx.HTTPError:
            pass
        time.sleep(0.2)
    raise AssertionError(f"Không khởi động lại được {service_name} trên cổng {port}.")


def _stop_proc(proc: subprocess.Popen | None) -> None:
    if proc is None or proc.poll() is not None:
        return
    if os.name == "nt":
        subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"], capture_output=True, timeout=10)
    else:
        os.killpg(proc.pid, signal.SIGTERM)


def _safe_get(client: httpx.Client, url: str) -> dict[str, object]:
    try:
        resp = client.get(url, timeout=2.0)
        return {"status_code": resp.status_code, "body": resp.json()}
    except httpx.HTTPError as exc:
        return {"status_code": None, "error": type(exc).__name__, "detail": str(exc)}


def _fetch_state(client: httpx.Client, urls: dict[str, str]) -> dict[str, object]:
    return {
        "health": {name: _safe_get(client, f"{url}/health") for name, url in urls.items()},
        "academic": _safe_get(client, f"{urls['academic']}/registrations"),
        "lms": _safe_get(client, f"{urls['lms']}/enrollments"),
        "finance": _safe_get(client, f"{urls['finance']}/invoices"),
        "notification": _safe_get(client, f"{urls['notification']}/notifications"),
        "hub_logs": _safe_get(client, f"{urls['hub']}/logs"),
    }


def _git_short_head() -> str:
    return subprocess.run(
        ["git", "rev-parse", "--short", "HEAD"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
    ).stdout.strip()


def test_tc05_hub_spof_when_hub_down(tmp_path: Path):
    base_port = _reserve_base_port()
    runtime = tmp_path / "runtime" / "hub_4app"
    urls = {name: f"http://127.0.0.1:{base_port + offset}" for name, (_, _, offset) in SERVICES.items()}
    base_cmd = [
        sys.executable,
        str(ROOT / "scripts" / "run_cluster.py"),
        "--profile",
        "hub_4app",
        "--runtime-dir",
        str(runtime),
        "--base-port",
        str(base_port),
    ]

    start_res = subprocess.run(
        base_cmd + ["start", "--timeout", "25"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=140,
    )
    assert start_res.returncode == 0, f"Start hub_4app failed:\n{start_res.stdout}\n{start_res.stderr}"

    restarted_hub: subprocess.Popen | None = None
    try:
        with httpx.Client(timeout=10.0, trust_env=False) as client:
            before = _fetch_state(client, urls)
            assert all(item["status_code"] == 200 for item in before["health"].values())

            killed_pid = _kill_service(runtime, "hub", f"{urls['hub']}/health")

            health_after_stop = {name: _safe_get(client, f"{url}/health") for name, url in urls.items()}
            assert health_after_stop["hub"]["status_code"] is None
            for svc in ("academic", "lms", "finance", "notification"):
                assert health_after_stop[svc]["status_code"] == 200

            req_payload = {
                "student_id": "SV003",
                "course_code": "THHT03",
                "semester": "2026-1",
            }
            t0 = time.monotonic()
            resp = client.post(f"{urls['academic']}/registrations", json=req_payload)
            elapsed_s = round(time.monotonic() - t0, 3)
            body = resp.json()

            assert resp.status_code == 503, body
            assert elapsed_s <= 8.0, f"Vượt ngân sách timeout 8s: {elapsed_s}s"
            assert body.get("integration_status") == "FAILED", body

            after_while_hub_down = _fetch_state(client, urls)
            assert after_while_hub_down["hub_logs"]["status_code"] is None
            assert len(after_while_hub_down["lms"]["body"]["items"]) == 0
            assert len(after_while_hub_down["finance"]["body"]["items"]) == 0
            assert len(after_while_hub_down["notification"]["body"]["items"]) == 0
            assert len(after_while_hub_down["academic"]["body"]["items"]) == 1

            # Bật lại Hub để kiểm tra hệ thống không tự gửi bù
            restarted_hub = _restart_service(runtime, base_port, "hub")
            time.sleep(1.0)
            after_hub_restart = _fetch_state(client, urls)
            assert after_hub_restart["health"]["hub"]["status_code"] == 200
            assert len(after_hub_restart["lms"]["body"]["items"]) == 0
            assert len(after_hub_restart["finance"]["body"]["items"]) == 0
            assert len(after_hub_restart["notification"]["body"]["items"]) == 0
            assert len(after_hub_restart["hub_logs"]["body"]["items"]) == 0

            if os.getenv("WRITE_FAILH_EVIDENCE") == "1":
                out = ROOT / "evidence" / "TC-05"
                out.mkdir(parents=True, exist_ok=True)
                (out / "before.json").write_text(
                    json.dumps(
                        {
                            "before_stop_hub": before,
                            "killed_hub_pid": killed_pid,
                            "health_after_stop_hub": health_after_stop,
                        },
                        ensure_ascii=False,
                        indent=2,
                    ),
                    encoding="utf-8",
                )
                (out / "request.json").write_text(
                    json.dumps(
                        {"method": "POST", "url": f"{urls['academic']}/registrations", "body": req_payload},
                        ensure_ascii=False,
                        indent=2,
                    ),
                    encoding="utf-8",
                )
                (out / "response.json").write_text(
                    json.dumps(
                        {"status_code": resp.status_code, "elapsed_seconds": elapsed_s, "body": body},
                        ensure_ascii=False,
                        indent=2,
                    ),
                    encoding="utf-8",
                )
                (out / "after.json").write_text(
                    json.dumps(
                        {
                            "while_hub_down": after_while_hub_down,
                            "after_hub_restart_no_replay": after_hub_restart,
                        },
                        ensure_ascii=False,
                        indent=2,
                    ),
                    encoding="utf-8",
                )
                (out / "logs.txt").write_text(
                    json.dumps(
                        {
                            "hub_logs_while_down": after_while_hub_down["hub_logs"],
                            "hub_logs_after_restart": after_hub_restart["hub_logs"],
                        },
                        ensure_ascii=False,
                        indent=2,
                    ),
                    encoding="utf-8",
                )
                now = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
                case_md = (
                    "# TC-05 — Lỗi SPOF khi dừng Integration Hub\n\n"
                    "Chủ trì: TV2. Mã việc: FAILH. Cấu hình: `ARCH=HUB`, `ENABLE_NOTIFICATION=1` (`hub_4app`), dừng Hub trước khi gửi.\n\n"
                    "**Trạng thái: Đạt kỹ thuật (chờ TV3 review).**\n\n"
                    f"- Phiên bản/commit nền: `{_git_short_head()}` (nhánh `feat/tv2-failh-spof-partial`)\n"
                    f"- Môi trường: {platform.system()} {platform.release()}, Python {platform.python_version()}\n"
                    f"- Thời điểm chạy: `{now}`\n"
                    "- Input: `TC-VALID-03` (`SV003`, `THHT03`, `2026-1`)\n"
                    f"- `event_id`: `{body.get('event_id')}`\n"
                    f"- `registration_id`: `{body.get('registration_id')}`\n"
                    f"- Thời gian phản hồi: `{elapsed_s}s` (đạt ngưỡng ≤ 8s)\n"
                    "- Kết quả thực tế: Sau khi dừng Hub, 4 dịch vụ còn lại vẫn `200/ok`. "
                    "Academic trả `503` với `integration_status = FAILED` (lưu 1 bản ghi FAILED tại Academic), "
                    "LMS / Finance / Notification đều có `0` bản ghi mới; `GET /logs` không gọi được khi Hub dừng. "
                    "Sau khi bật lại Hub, các dịch vụ đích và `GET /logs` vẫn có `0` bản ghi — xác nhận không tự gửi bù ngoài chính sách hiện có.\n"
                    "- Bằng chứng đính kèm: `before.json`, `request.json`, `response.json`, `after.json`, `logs.txt`.\n"
                )
                (out / "case.md").write_text(case_md, encoding="utf-8")
    finally:
        _stop_proc(restarted_hub)
        subprocess.run(base_cmd + ["stop"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", timeout=100)


def test_tc07_hub_partial_when_finance_down(tmp_path: Path):
    base_port = _reserve_base_port()
    runtime = tmp_path / "runtime" / "hub_4app"
    urls = {name: f"http://127.0.0.1:{base_port + offset}" for name, (_, _, offset) in SERVICES.items()}
    base_cmd = [
        sys.executable,
        str(ROOT / "scripts" / "run_cluster.py"),
        "--profile",
        "hub_4app",
        "--runtime-dir",
        str(runtime),
        "--base-port",
        str(base_port),
    ]

    start_res = subprocess.run(
        base_cmd + ["start", "--timeout", "25"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=140,
    )
    assert start_res.returncode == 0, f"Start hub_4app failed:\n{start_res.stdout}\n{start_res.stderr}"

    restarted_finance: subprocess.Popen | None = None
    try:
        with httpx.Client(timeout=12.0, trust_env=False) as client:
            before = _fetch_state(client, urls)
            assert all(item["status_code"] == 200 for item in before["health"].values())

            killed_pid = _kill_service(runtime, "finance", f"{urls['finance']}/health")

            health_after_stop = {name: _safe_get(client, f"{url}/health") for name, url in urls.items()}
            assert health_after_stop["finance"]["status_code"] is None
            for svc in ("hub", "academic", "lms", "notification"):
                assert health_after_stop[svc]["status_code"] == 200

            req_payload = {
                "student_id": "SV005",
                "course_code": "THHT02",
                "semester": "2026-1",
            }
            resp = client.post(f"{urls['academic']}/registrations", json=req_payload)
            body = resp.json()

            assert resp.status_code == 200, body
            assert body["integration_status"] == "PARTIAL", body

            by_target = {d["target"]: d for d in body["deliveries"]}
            assert set(by_target) == {"lms", "finance", "notification"}
            assert by_target["lms"]["status"] == "SUCCESS"
            assert by_target["notification"]["status"] == "SUCCESS"
            assert by_target["finance"]["status"] == "FAILED"
            finance_error = by_target["finance"]["error"]
            assert finance_error in {"CONNECTION_ERROR", "TIMEOUT"}, by_target["finance"]

            event_id = body["event_id"]
            registration_id = body["registration_id"]

            after_while_finance_down = _fetch_state(client, urls)
            assert len(after_while_finance_down["lms"]["body"]["items"]) == 1
            assert len(after_while_finance_down["notification"]["body"]["items"]) == 1
            notif_item = after_while_finance_down["notification"]["body"]["items"][0]
            assert notif_item["status"] == "SIMULATED"
            assert notif_item["event_id"] == event_id
            assert notif_item["registration_id"] == registration_id
            assert after_while_finance_down["finance"]["status_code"] is None

            hub_logs = client.get(f"{urls['hub']}/logs", params={"event_id": event_id}).json()["items"]
            assert len(hub_logs) == 3
            log_status = {item["target"]: item["status"] for item in hub_logs}
            assert log_status == {"lms": "SUCCESS", "finance": "FAILED", "notification": "SUCCESS"}

            # Bật lại Finance và truy vấn theo ID để kiểm tra không tự rollback & không tự gửi bù
            restarted_finance = _restart_service(runtime, base_port, "finance")
            time.sleep(1.0)
            after_finance_restart = _fetch_state(client, urls)
            assert after_finance_restart["health"]["finance"]["status_code"] == 200
            finance_items = after_finance_restart["finance"]["body"]["items"]
            matching_invoices = [
                inv
                for inv in finance_items
                if inv.get("event_id") == event_id or inv.get("registration_id") == registration_id
            ]
            assert len(matching_invoices) == 0
            assert len(after_finance_restart["lms"]["body"]["items"]) == 1
            assert len(after_finance_restart["notification"]["body"]["items"]) == 1

            if os.getenv("WRITE_FAILH_EVIDENCE") == "1":
                out = ROOT / "evidence" / "TC-07"
                out.mkdir(parents=True, exist_ok=True)
                (out / "before.json").write_text(
                    json.dumps(
                        {
                            "before_stop_finance": before,
                            "killed_finance_pid": killed_pid,
                            "health_after_stop_finance": health_after_stop,
                        },
                        ensure_ascii=False,
                        indent=2,
                    ),
                    encoding="utf-8",
                )
                (out / "request.json").write_text(
                    json.dumps(
                        {"method": "POST", "url": f"{urls['academic']}/registrations", "body": req_payload},
                        ensure_ascii=False,
                        indent=2,
                    ),
                    encoding="utf-8",
                )
                (out / "response.json").write_text(
                    json.dumps({"status_code": resp.status_code, "body": body}, ensure_ascii=False, indent=2),
                    encoding="utf-8",
                )
                (out / "after.json").write_text(
                    json.dumps(
                        {
                            "while_finance_down": after_while_finance_down,
                            "after_finance_restart_no_replay_no_rollback": after_finance_restart,
                        },
                        ensure_ascii=False,
                        indent=2,
                    ),
                    encoding="utf-8",
                )
                (out / "logs.txt").write_text(
                    json.dumps(hub_logs, ensure_ascii=False, indent=2), encoding="utf-8"
                )
                now = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
                case_md = (
                    "# TC-07 — Lỗi từng phần khi dừng Finance trên kiến trúc Hub\n\n"
                    "Chủ trì: TV2. Mã việc: FAILH. Cấu hình: `ARCH=HUB`, `ENABLE_NOTIFICATION=1` (`hub_4app`), dừng Finance trước khi gửi.\n\n"
                    "**Trạng thái: Đạt kỹ thuật (chờ TV3 review).**\n\n"
                    f"- Phiên bản/commit nền: `{_git_short_head()}` (nhánh `feat/tv2-failh-spof-partial`)\n"
                    f"- Môi trường: {platform.system()} {platform.release()}, Python {platform.python_version()}\n"
                    f"- Thời điểm chạy: `{now}`\n"
                    "- Input: `TC-VALID-05` (`SV005`, `THHT02`, `2026-1`)\n"
                    f"- `event_id`: `{event_id}`\n"
                    f"- `registration_id`: `{registration_id}`\n"
                    "- Kết quả thực tế: Academic trả `200` với `integration_status = PARTIAL`. "
                    f"LMS (`ENROLLED`) và Notification (`SIMULATED`, khớp `event_id`/`registration_id`) đều `SUCCESS`, Finance `FAILED` (`{finance_error}`); "
                    "`GET /logs` tại Hub ghi nhận đủ 3 bản ghi (`lms: SUCCESS`, `finance: FAILED`, `notification: SUCCESS`). "
                    "Sau khi bật lại Finance, truy vấn hóa đơn theo ID có `0` bản ghi, còn LMS và Notification giữ nguyên dữ liệu — xác nhận không tự rollback và không tự gửi bù.\n"
                    "- Bằng chứng đính kèm: `before.json`, `request.json`, `response.json`, `after.json`, `logs.txt`.\n"
                )
                (out / "case.md").write_text(case_md, encoding="utf-8")
    finally:
        _stop_proc(restarted_finance)
        subprocess.run(base_cmd + ["stop"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", timeout=100)