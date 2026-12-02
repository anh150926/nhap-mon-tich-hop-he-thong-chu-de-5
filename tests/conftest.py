"""Lazy isolated fixtures; collection never starts or resets services."""

from __future__ import annotations

import json
import os
import shutil
import socket
import subprocess
import sys
import urllib.error
import urllib.request
import uuid
from dataclasses import dataclass
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def pytest_addoption(parser):
    group = parser.getgroup("e2e")
    group.addoption("--demo-profile", choices=("p2p_3app", "hub_3app", "p2p_4app"), default="p2p_3app")
    group.addoption("--evidence-dir", default=None, help="directory for E2E request/response and runner logs")


def _reserve_base(profile: str) -> int:
    offsets = (0, 1, 2, 3) if profile == "hub_3app" else ((1, 2, 3, 4) if profile == "p2p_4app" else (1, 2, 3))
    for base in range(18000, 59996):
        sockets = []
        try:
            for offset in offsets:
                sock = socket.socket()
                sock.bind(("127.0.0.1", base + offset))
                sockets.append(sock)
            return base
        except OSError:
            pass
        finally:
            for sock in sockets:
                sock.close()
    raise RuntimeError("No free contiguous localhost port range found")


@dataclass
class DemoCluster:
    profile: str
    base_port: int
    runtime: Path
    evidence: Path
    event_id: str | None = None
    registration_id: str | None = None

    def record_exchange(self, label: str, request_data: dict, response_data: dict) -> Path:
        safe_label = "".join(char if char.isalnum() or char in "-_" else "_" for char in label)
        path = self.evidence / f"{safe_label}.json"
        path.write_text(json.dumps({"request": request_data, "response": response_data}, ensure_ascii=False, indent=2), encoding="utf-8")
        return path

    def health(self, service: str) -> dict:
        offset = {"hub": 0, "academic": 1, "lms": 2, "finance": 3, "notification": 4}[service]
        url = f"http://127.0.0.1:{self.base_port + offset}/health"
        req = {"method": "GET", "url": url}
        try:
            with urllib.request.urlopen(url, timeout=3) as response:
                data = {"status_code": response.status, "body": response.read().decode("utf-8")}
        except (OSError, urllib.error.URLError) as exc:
            data = {"status_code": None, "error": str(exc)}
        self.record_exchange(f"health-{service}", req, data)
        return data


@pytest.fixture
def demo_cluster(request, tmp_path):
    """Start isolated services only when a test explicitly requests this fixture."""
    profile = request.config.getoption("--demo-profile")
    base_port = _reserve_base(profile)
    runtime = tmp_path / "runtime" / profile
    evidence_root = request.config.getoption("--evidence-dir")
    evidence = (Path(evidence_root).resolve() / f"{profile}-{uuid.uuid4().hex[:8]}" if evidence_root else tmp_path / "evidence")
    evidence.mkdir(parents=True, exist_ok=True)
    reset = [sys.executable, str(ROOT / "scripts/reset_demo.py"), "--profile", profile, "--runtime-dir", str(runtime), "--yes"]
    base = [sys.executable, str(ROOT / "scripts/run_cluster.py"), "--profile", profile,
            "--runtime-dir", str(runtime), "--base-port", str(base_port)]
    try:
        result = subprocess.run(reset, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", timeout=15)
        (evidence / "reset.txt").write_text(result.stdout + result.stderr, encoding="utf-8")
        if result.returncode:
            pytest.fail(f"Reset failed: {result.stdout}\n{result.stderr}")
        result = subprocess.run(base + ["start", "--timeout", "25"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", timeout=140)
        (evidence / "start.txt").write_text(result.stdout + result.stderr, encoding="utf-8")
        if result.returncode:
            pytest.fail(f"Cluster start failed: {result.stdout}\n{result.stderr}")
        yield DemoCluster(profile, base_port, runtime, evidence)
    finally:
        if (runtime / "run_cluster.json").exists():
            result = subprocess.run(base + ["stop"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", timeout=100)
            (evidence / "stop.txt").write_text(result.stdout + result.stderr, encoding="utf-8")
            for service_log in runtime.glob("*.log"):
                shutil.copy2(service_log, evidence / f"{service_log.stem}.txt")
            if result.returncode:
                pytest.fail(f"Cluster stop failed; inspect {evidence / 'stop.txt'}")
            offsets = (0, 1, 2, 3) if profile == "hub_3app" else ((1, 2, 3, 4) if profile == "p2p_4app" else (1, 2, 3))
            listening = []
            for offset in offsets:
                with socket.socket() as sock:
                    sock.settimeout(0.5)
                    if sock.connect_ex(("127.0.0.1", base_port + offset)) == 0:
                        listening.append(base_port + offset)
            if listening:
                pytest.fail(f"Runner left listening ports after stop: {listening}")
            result = subprocess.run(reset, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", timeout=15)
            (evidence / "reset-after.txt").write_text(result.stdout + result.stderr, encoding="utf-8")
            if result.returncode or list(runtime.glob("*.db")):
                pytest.fail(f"Reset after stop failed; inspect {evidence / 'reset-after.txt'}")
            (evidence / "cleanup.json").write_text(json.dumps({"ports_closed": True, "databases_removed": True,
                "runner_record_removed": not (runtime / "run_cluster.json").exists()}), encoding="utf-8")


@pytest.fixture
def demo_profile(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    """Isolated profile env for service/API tests; callers opt into starting servers."""
    runtime=tmp_path/"runtime"; runtime.mkdir()
    values={"DEMO_DATA_DIR":str(runtime),"RUNTIME_DIR":str(runtime),"SEED_FILE":str(ROOT/"data"/"seed_data.json"),"ACADEMIC_DB_PATH":str(runtime/"academic.db"),"LMS_DB_PATH":str(runtime/"lms.db"),"FINANCE_DB_PATH":str(runtime/"finance.db"),"NOTIFICATION_DB_PATH":str(runtime/"notification.db"),"HUB_LOG_DB_PATH":str(runtime/"hub_logs.db")}
    for key,value in values.items(): monkeypatch.setenv(key,value)
    return runtime

@pytest.fixture
def run_demo_cluster():
    """Factory to start/stop a chosen RUN01 profile explicitly within a test."""
    started=[]
    def manage(action: str, profile: str="p2p_3app", timeout: float=30):
        result=subprocess.run([sys.executable,str(ROOT/"scripts"/"run_cluster.py"),action,"--profile",profile,"--timeout",str(timeout)],cwd=ROOT,text=True,encoding="utf-8",capture_output=True,timeout=150)
        if result.returncode: raise RuntimeError(result.stdout+result.stderr)
        if action=="start": started.append(profile)
        if action=="stop" and profile in started: started.remove(profile)
        return result.stdout
    yield manage
    for profile in reversed(started):
        subprocess.run([sys.executable,str(ROOT/"scripts"/"run_cluster.py"),"stop","--profile",profile],cwd=ROOT,capture_output=True)
