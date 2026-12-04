"""TV2/EXTH (TC-04): Kiểm thử E2E Hub 4-app (thêm Notification) trên tiến trình thật."""
from __future__ import annotations

from datetime import datetime, timezone
import json
import os
from pathlib import Path
import platform
import socket
import subprocess
import sys

import httpx

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE_DIR = ROOT / "evidence" / "TC-04"


def _reserve_base_port() -> int:
    for base in range(18500, 59990):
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


def _fetch_state(client: httpx.Client, urls: dict[str, str]) -> dict[str, object]:
    return {
        "health": {name: client.get(f"{url}/health").json() for name, url in urls.items()},
        "academic": client.get(f"{urls['academic']}/registrations").json(),
        "lms": client.get(f"{urls['lms']}/enrollments").json(),
        "finance": client.get(f"{urls['finance']}/invoices").json(),
        "notification": client.get(f"{urls['notification']}/notifications").json(),
        "hub_logs": client.get(f"{urls['hub']}/logs").json(),
    }


def test_tc04_hub_4app_extension(tmp_path: Path):
    base_port = _reserve_base_port()
    runtime = tmp_path / "runtime" / "hub_4app"
    urls = {
        "hub": f"http://127.0.0.1:{base_port}",
        "academic": f"http://127.0.0.1:{base_port + 1}",
        "lms": f"http://127.0.0.1:{base_port + 2}",
        "finance": f"http://127.0.0.1:{base_port + 3}",
        "notification": f"http://127.0.0.1:{base_port + 4}",
    }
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

    try:
        with httpx.Client(timeout=12.0, trust_env=False) as client:
            before = _fetch_state(client, urls)

            req_payload = {
                "student_id": "SV002",
                "course_code": "THHT02",
                "semester": "2026-1",
            }
            resp = client.post(f"{urls['academic']}/registrations", json=req_payload)
            body = resp.json()

            assert resp.status_code == 201, body
            assert body["integration_status"] == "SUCCESS", body

            deliveries = body["deliveries"]
            assert [d["target"] for d in deliveries] == ["lms", "finance", "notification"]
            assert all(d["status"] == "SUCCESS" and d["http_status"] == 201 for d in deliveries)

            event_id = body["event_id"]
            registration_id = body["registration_id"]
            assert event_id and registration_id

            after = _fetch_state(client, urls)

            assert len(after["lms"]["items"]) == 1
            assert len(after["finance"]["items"]) == 1
            assert len(after["notification"]["items"]) == 1

            noti = after["notification"]["items"][0]
            assert noti["event_id"] == event_id
            assert noti["registration_id"] == registration_id
            assert noti["channel"] == "mock"
            assert noti["status"] == "SIMULATED"
            assert "THHT02" in noti["content"] and "2026-1" in noti["content"]

            hub_logs = client.get(f"{urls['hub']}/logs", params={"event_id": event_id}).json()["items"]
            assert len(hub_logs) == 3
            assert {item["target"] for item in hub_logs} == {"lms", "finance", "notification"}
            assert all(item["status"] == "SUCCESS" for item in hub_logs)

            if os.getenv("WRITE_TC04_EVIDENCE") == "1":
                EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
                (EVIDENCE_DIR / "before.json").write_text(
                    json.dumps(before, ensure_ascii=False, indent=2), encoding="utf-8"
                )
                (EVIDENCE_DIR / "request.json").write_text(
                    json.dumps(
                        {"method": "POST", "url": f"{urls['academic']}/registrations", "body": req_payload},
                        ensure_ascii=False,
                        indent=2,
                    ),
                    encoding="utf-8",
                )
                (EVIDENCE_DIR / "response.json").write_text(
                    json.dumps({"status_code": resp.status_code, "body": body}, ensure_ascii=False, indent=2),
                    encoding="utf-8",
                )
                (EVIDENCE_DIR / "after.json").write_text(
                    json.dumps(after, ensure_ascii=False, indent=2), encoding="utf-8"
                )
                (EVIDENCE_DIR / "logs.txt").write_text(
                    json.dumps(hub_logs, ensure_ascii=False, indent=2), encoding="utf-8"
                )
                commit = subprocess.run(
                    ["git", "rev-parse", "--short", "HEAD"],
                    cwd=ROOT,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                ).stdout.strip()
                branch = subprocess.run(
                    ["git", "branch", "--show-current"], cwd=ROOT, capture_output=True,
                    text=True, encoding="utf-8",
                ).stdout.strip() or "snapshot ngoài Git"
                now = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
                case_md = (
                    "# TC-04 — Mở rộng Hub lên 4 ứng dụng (thêm Notification)\n\n"
                    "Chủ trì: TV2. Mã việc: EXTH. Cấu hình: `ARCH=HUB`, `ENABLE_NOTIFICATION=1` (`hub_4app`).\n\n"
                    "**Trạng thái: Đạt kỹ thuật (chờ TV1 review theo kế hoạch).**\n\n"
                    f"- Phiên bản/commit nền: `{commit}` (nhánh `{branch}`)\n"
                    f"- Môi trường: {platform.system()} {platform.release()}, Python {platform.python_version()}\n"
                    f"- Thời điểm chạy: `{now}`\n"
                    f"- Input: `TC-VALID-02` (`SV002`, `THHT02`, `2026-1`)\n"
                    f"- `event_id`: `{event_id}`\n"
                    f"- `registration_id`: `{registration_id}`\n"
                    "- Kết quả thực tế: Academic trả `201`, `integration_status = SUCCESS`, "
                    "Hub định tuyến đủ 3 đích (`lms`, `finance`, `notification` đều `201/SUCCESS`), "
                    "`GET /logs` ghi nhận 3 bản ghi, `GET /notifications` có 1 bản ghi `SIMULATED`, "
                    "không sửa code nghiệp vụ của Academic/LMS/Finance.\n"
                    "- Bằng chứng đính kèm: `before.json`, `request.json`, `response.json`, "
                    "`after.json`, `logs.txt`, `diff_hub.txt`.\n"
                )
                (EVIDENCE_DIR / "case.md").write_text(case_md, encoding="utf-8")
    finally:
        subprocess.run(base_cmd + ["stop"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", timeout=100)
