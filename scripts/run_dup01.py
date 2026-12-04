"""Run destination idempotency checks and save TC-08 HTTP evidence."""
from __future__ import annotations

import json
import argparse
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
EVIDENCE_ROOT = ROOT / "evidence" / "TC-08"

from services.finance.app import create_app as create_finance_app
from services.lms.app import create_app as create_lms_app
from services.notification.app import create_app as create_notification_app


def _exchange(client: TestClient, method: str, path: str, **kwargs):
    response = client.request(method, path, **kwargs)
    try:
        body = response.json()
    except ValueError:
        body = response.text
    return {"request": {"method": method, "path": path, **kwargs},
            "response": {"status_code": response.status_code, "body": body}}


def _run_service(name: str, app, endpoint: str, list_endpoint: str, payload: dict):
    service_dir = EVIDENCE_ROOT / name
    service_dir.mkdir(parents=True, exist_ok=True)
    with TestClient(app) as client:
        before = _exchange(client, "GET", list_endpoint)
        created = _exchange(client, "POST", endpoint, json=payload)
        replay = _exchange(client, "POST", endpoint, json=payload)
        after_replay = _exchange(client, "GET", list_endpoint)

        changed_payload = dict(payload)
        changed_payload[next(key for key in payload if key not in {"event_id", "registration_id"})] = "changed-content"
        event_conflict = _exchange(client, "POST", endpoint, json=changed_payload)
        registration_conflict_payload = {**payload, "event_id": payload["event_id"] + "-other"}
        registration_conflict = _exchange(client, "POST", endpoint, json=registration_conflict_payload)
        after_conflicts = _exchange(client, "GET", list_endpoint)

    results = {
        "before": before,
        "created": created,
        "replay": replay,
        "after_replay": after_replay,
        "event_payload_conflict": event_conflict,
        "registration_id_conflict": registration_conflict,
        "after_conflicts": after_conflicts,
    }
    assert created["response"]["status_code"] == 201, (name, created)
    assert replay["response"]["status_code"] == 200, (name, replay)
    assert replay["response"]["body"] == created["response"]["body"], name
    assert event_conflict["response"]["status_code"] == 409, (name, event_conflict)
    assert registration_conflict["response"]["status_code"] == 409, (name, registration_conflict)
    before_count = len(before["response"]["body"]["items"])
    assert len(after_replay["response"]["body"]["items"]) == before_count + 1, name
    assert len(after_conflicts["response"]["body"]["items"]) == before_count + 1, name
    (service_dir / "exchanges.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return {
        "service": name,
        "before_count": before_count,
        "after_replay_count": len(after_replay["response"]["body"]["items"]),
        "after_conflicts_count": len(after_conflicts["response"]["body"]["items"]),
        "create_status": created["response"]["status_code"],
        "replay_status": replay["response"]["status_code"],
        "event_conflict_status": event_conflict["response"]["status_code"],
        "registration_conflict_status": registration_conflict["response"]["status_code"],
    }


def main() -> int:
    global EVIDENCE_ROOT
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "evidence" / "dup01_runs" /
                        datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ"))
    args = parser.parse_args()
    EVIDENCE_ROOT = args.output.resolve()
    if EVIDENCE_ROOT.exists() and any(EVIDENCE_ROOT.iterdir()):
        parser.error("Output directory is not empty; use a new directory to preserve existing evidence")
    EVIDENCE_ROOT.mkdir(parents=True, exist_ok=True)
    summary = {
        "task": "DUP01 / TC-08",
        "transport": "in_process_testclient",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "method": "FastAPI TestClient over destination HTTP routes; isolated temporary SQLite DBs",
        "services": [],
    }
    with tempfile.TemporaryDirectory(prefix="dup01-") as temporary:
        root = Path(temporary)
        summary["services"].append(_run_service(
            "lms",
            create_lms_app(str(root / "lms.db")),
            "/enrollments", "/enrollments",
            {"event_id": "dup01-lms-event", "registration_id": "dup01-lms-registration",
             "learner_code": "SV001", "class_id": "THHT01", "full_name": "Sinh vien demo", "semester": "2026-1"},
        ))
        summary["services"].append(_run_service(
            "finance",
            create_finance_app(db_path=str(root / "finance.db")),
            "/invoices", "/invoices",
            {"event_id": "dup01-finance-event", "registration_id": "dup01-finance-registration",
             "payer_id": "SV001", "course_ref": "THHT01", "credits": 3, "semester": "2026-1"},
        ))
        summary["services"].append(_run_service(
            "notification",
            create_notification_app(db_path=str(root / "notification.db")),
            "/notify", "/notifications",
            {"event_id": "dup01-notification-event", "registration_id": "dup01-notification-registration",
             "recipient": "sv01@demo.example", "channel": "mock", "content": "Da ghi nhan yeu cau dang ky"},
        ))

    summary["status"] = "passed"
    (EVIDENCE_ROOT / "run.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
