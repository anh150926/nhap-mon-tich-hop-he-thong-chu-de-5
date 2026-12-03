"""TV1 delivery verification: real HTTP, isolated DBs, source hashes and test reports.

Run using a newly installed venv for clean-environment evidence. This command
does not install dependencies, change Git, reset existing demo profiles or send
notifications outside the mock service.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import importlib.metadata
import json
import os
import socket
from pathlib import Path
import subprocess
import sys
import tempfile
import time
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]
from run_p2p_baseline import run_command
from tools import delivery_contract
from tools.delivery_contract import REQUIRED_SUITE_CASES, REQUIRED_HTTP_CASES, validate_suite_report


def save(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def source_hashes() -> dict[str, str]:
    return delivery_contract.source_hashes(ROOT)


def selected_snapshot(cluster, services, **params) -> dict:
    endpoints = {"academic": "/registrations", "lms": "/enrollments", "finance": "/invoices",
                 "notification": "/notifications", "hub": "/logs"}
    result = {}
    for name in services:
        response = cluster.request("GET", name, endpoints[name], params=params or None)
        assert response.status_code == 200, response.text
        result[name] = response.json()["items"]
    return result


def pytest_suite(output: Path) -> dict:
    command = [sys.executable, "-m", "pytest", "-q", "--junitxml", str(output / "full_suite.xml"),
               "--evidence-dir", str(output / "runner_smoke")]
    try:
        result = run_command(command, dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1"), 360)
    except subprocess.TimeoutExpired as exc:
        text = str(exc.output or "") + str(exc.stderr or "")
        (output / "pytest.txt").write_text(text + "\nTimeout: owned command tree was stopped.\n", encoding="utf-8")
        raise
    (output / "pytest.txt").write_text(result.stdout + result.stderr, encoding="utf-8")
    if result.returncode:
        raise RuntimeError(f"pytest exited {result.returncode}; inspect {output / 'pytest.txt'}")
    return dict(validate_suite_report(output / "full_suite.xml"), command=command)


def normal_case(cluster) -> dict:
    before = cluster.snapshot()
    assert all(not rows for rows in before.values())
    request = dict(student_id="SV001", course_code="THHT01", semester="2026-1")
    response = cluster.request("POST", "academic", "/registrations", request)
    assert response.status_code == 201, response.text
    body = response.json()
    assert body["integration_status"] == "SUCCESS"
    expected_targets = {"lms", "finance"} | ({"notification"} if "notification" in before else set())
    assert {d["target"] for d in body["deliveries"]} == expected_targets
    assert len(body["deliveries"]) == len(expected_targets)
    assert all(d["status"] == "SUCCESS" for d in body["deliveries"])
    after = cluster.snapshot(event_id=body["event_id"])
    for name in ("academic", "lms", "finance"):
        assert len(after[name]) == 1
        assert after[name][0]["event_id"] == body["event_id"]
        assert after[name][0]["registration_id"] == body["registration_id"]
    invoice = after["finance"][0]
    assert invoice["amount"] == invoice["credits"] * invoice["unit_price"] == 1500000
    if "notification" in after:
        notification = after["notification"][0]
        assert len(after["notification"]) == 1 and notification["status"] == "SIMULATED"
        assert notification["recipient"] == "sv01@demo.example"
        assert notification["event_id"] == body["event_id"]
        assert notification["registration_id"] == body["registration_id"]
    if "hub" in after:
        assert len(after["hub"]) == len(expected_targets)
        assert {row["target"] for row in after["hub"]} == expected_targets
        assert all(row["status"] == "SUCCESS" for row in after["hub"])
        assert all(row["event_id"] == body["event_id"] for row in after["hub"])
    return dict(request=request, response={"http_status": response.status_code, "body": body}, before=before, after=after)


def finance_down_case(cluster) -> dict:
    before = cluster.snapshot()
    cluster.stop_service("finance")
    request = dict(student_id="SV004", course_code="THHT01", semester="2026-1")
    response = cluster.request("POST", "academic", "/registrations", request)
    body = response.json()
    assert response.status_code == 200 and body["integration_status"] == "PARTIAL", body
    assert {d["target"]: d["status"] for d in body["deliveries"]} == {
        "lms": "SUCCESS", "finance": "FAILED", "notification": "SUCCESS"}
    after = selected_snapshot(cluster, ("academic", "lms", "notification"), event_id=body["event_id"])
    assert all(len(rows) == 1 for rows in after.values())
    cluster.start_service("finance")
    recovered = cluster.snapshot(event_id=body["event_id"])
    assert recovered["finance"] == []
    duplicate = cluster.request("POST", "academic", "/registrations", request)
    assert duplicate.status_code == 409
    assert cluster.snapshot(event_id=body["event_id"])["finance"] == []
    return dict(request=request, response={"http_status": response.status_code, "body": body},
                before=before, after=after, after_recovery=recovered,
                duplicate_status=duplicate.status_code, automatic_replay=False)


def hub_down_case(cluster) -> dict:
    before = cluster.snapshot()
    cluster.stop_service("hub")
    health = {}
    for name in ("academic", "lms", "finance"):
        response = cluster.request("GET", name, "/health")
        assert response.status_code == 200
        health[name] = response.json()
    request = dict(student_id="SV002", course_code="THHT02", semester="2026-1")
    response = cluster.request("POST", "academic", "/registrations", request)
    body = response.json()
    assert response.status_code == 503 and body["integration_status"] == "FAILED", body
    assert len(body["deliveries"]) == 1 and body["deliveries"][0]["target"] == "hub"
    after = cluster.snapshot(services=("academic", "lms", "finance"), event_id=body["event_id"])
    assert len(after["academic"]) == 1 and after["lms"] == after["finance"] == []
    cluster.start_service("hub")
    recovered = cluster.snapshot(event_id=body["event_id"])
    assert recovered["hub"] == recovered["lms"] == recovered["finance"] == []
    return dict(request=request, response={"http_status": response.status_code, "body": body},
                health_without_hub=health, before=before, after=after, after_recovery=recovered,
                scope="Hub baseline 3-app reviewer check; does not replace FAILH 4-app")


def lms_down_hub_case(cluster) -> dict:
    before = cluster.snapshot()
    cluster.stop_service("lms")
    request = dict(student_id="SV003", course_code="THHT03", semester="2026-1")
    response = cluster.request("POST", "academic", "/registrations", request)
    body = response.json()
    assert response.status_code == 200 and body["integration_status"] == "PARTIAL", body
    assert {d["target"]: d["status"] for d in body["deliveries"]} == {"lms": "FAILED", "finance": "SUCCESS"}
    after = cluster.snapshot(services=("academic", "finance", "hub"), event_id=body["event_id"])
    assert len(after["finance"]) == 1 and len(after["hub"]) == 2
    assert after["finance"][0]["amount"] == 2200000
    return dict(request=request, response={"http_status": response.status_code, "body": body}, before=before, after=after,
                scope="HUB01 keeps dispatching after first target fails")


def case_specifications():
    from p2p_support import P2PCluster
    from test_e2e_hub import HubCluster
    return [
        ("p2p_3app", lambda p: P2PCluster(p), normal_case),
        ("hub_3app", HubCluster, normal_case),
        ("p2p_4app", lambda p: P2PCluster(p, notification=True), normal_case),
        ("hub_4app", lambda p: P2PCluster(p, notification=True, architecture="HUB"), normal_case),
        ("p2p_finance_down", lambda p: P2PCluster(p, notification=True), finance_down_case),
        ("hub_baseline_down", HubCluster, hub_down_case),
        ("hub_baseline_lms_down", HubCluster, lms_down_hub_case),
    ]


def verify_closed_ports(urls: dict, timeout: float = 5) -> None:
    deadline = time.monotonic() + timeout
    while True:
        listening = []
        for url in urls.values():
            parsed = urlsplit(url)
            with socket.socket() as probe:
                probe.settimeout(0.25)
                if probe.connect_ex((parsed.hostname, parsed.port)) == 0:
                    listening.append(url)
        if not listening:
            return
        if time.monotonic() >= deadline:
            raise RuntimeError("Service still listening after teardown: " + ", ".join(listening))
        time.sleep(0.1)


def real_cases(output: Path) -> list[dict]:
    summaries = []
    with tempfile.TemporaryDirectory(prefix="tv1-clean-http-") as temporary:
        for name, factory, action in case_specifications():
            directory = Path(temporary) / name
            cluster = None
            details = {}
            status = "failed"
            error = None
            target = output / "http_cases" / name
            try:
                cluster = factory(directory)
                with cluster:
                    details = action(cluster)
                if not cluster.cleanup or not cluster.cleanup["processes_exited"] or cluster.cleanup["errors"]:
                    raise RuntimeError("Case teardown did not confirm process shutdown")
                verify_closed_ports(cluster.urls)
                status = "passed"
            except Exception as exc:
                error = {"type": type(exc).__name__, "message": str(exc)}
                raise
            finally:
                cleanup = getattr(cluster, "cleanup", None)
                profile = getattr(cluster, "profile", None)
                save(target / "case.json", dict(status=status, profile=profile, cleanup=cleanup, error=error,
                                                ports_closed=status == "passed", exchanges=getattr(cluster, "exchanges", []), **details))
                for key in ("request", "response", "before", "after"):
                    if key in details:
                        save(target / f"{key}.json", details[key])
                logs = "\n".join(f"=== {p.name} ===\n{p.read_text(encoding='utf-8',errors='replace')}" for p in sorted(directory.glob("*.log")))
                (target / "logs.txt").write_text(logs, encoding="utf-8")
                summaries.append(dict(case=name, profile=profile, status=status, cleanup=cleanup, error=error))
                save(output / "http_cases.json", summaries)
            print(json.dumps(summaries[-1]), flush=True)
    return summaries


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--skip-pytest", action="store_true", help="Run only HTTP checks; report explicitly omits the suite")
    args = parser.parse_args()
    output = args.output.resolve()
    if output.exists() and any(output.iterdir()):
        parser.error("Use a new empty output directory; existing evidence is preserved")
    output.mkdir(parents=True, exist_ok=True)
    report = dict(started_at=datetime.now(timezone.utc).isoformat(), status="running",
                  python=sys.version, executable=sys.executable, platform=sys.platform,
                  machine_count=1, independent_student_runs=False, group_m05_accepted=False,
                  hub_4app_tested=False, reviewer_execution="Codex under TV1 authorization; no formal signature required")
    save(output / "run.json", report)
    try:
        report["source_sha256"] = source_hashes()
        report["packages"] = {name: importlib.metadata.version(name) for name in ("fastapi", "uvicorn", "pytest", "httpx", "pydantic", "starlette")}
        report["pytest"] = dict(status="not_run") if args.skip_pytest else pytest_suite(output)
        report["http_cases"] = real_cases(output)
        if {c["case"] for c in report["http_cases"] if c["status"] == "passed"} != REQUIRED_HTTP_CASES:
            raise ValueError("Required HTTP verification cases are missing")
        report["hub_4app_tested"] = any(c["case"] == "hub_4app" and c["status"] == "passed"
                                         for c in report["http_cases"])
        report["source_unchanged_during_run"] = source_hashes() == report["source_sha256"]
        assert report["source_unchanged_during_run"]
        report["status"] = "http_checks_passed_pytest_not_run" if args.skip_pytest else "technical_checks_passed"
        code = 0
    except Exception as exc:
        report.update(status="failed", error={"type": type(exc).__name__, "message": str(exc)})
        code = 1
    finally:
        if (output / "http_cases.json").exists():
            report["http_cases"] = json.loads((output / "http_cases.json").read_text(encoding="utf-8"))
        if "source_sha256" in report:
            try:
                report["source_unchanged_during_run"] = source_hashes() == report["source_sha256"]
                if not report["source_unchanged_during_run"]:
                    report.update(status="failed", error={"type": "SourceChanged", "message": "Source changed during verification"})
                    code = 1
            except Exception as exc:
                report.update(status="failed", source_verification_error=str(exc))
                code = 1
        report["finished_at"] = datetime.now(timezone.utc).isoformat()
        save(output / "run.json", report)
    print(json.dumps({"output": str(output), "status": report["status"], "pytest": report.get("pytest"),
                      "http_cases": len(report.get("http_cases", [])), "error": report.get("error")}, ensure_ascii=False))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
