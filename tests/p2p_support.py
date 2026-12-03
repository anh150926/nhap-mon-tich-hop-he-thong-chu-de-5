"""TV1 E2EP-only HTTP harness, independent of the pending shared E2E00 runner.

Every service has its own OS process and SQLite file. No mock transport,
cross-service DB access or profile reset is used. Nothing starts on import.
"""
from contextlib import AbstractContextManager
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import time

import httpx

ROOT = Path(__file__).resolve().parents[1]
ENDPOINTS = {"academic": "/registrations", "lms": "/enrollments", "finance": "/invoices"}
MODULES = {"academic": "services.academic.app:app", "lms": "services.lms.app:app",
           "finance": "services.finance.app:create_app"}


class P2PCluster(AbstractContextManager):
    def __init__(self, directory: Path, seed_file: Path | None = None, notification: bool = False,
                 architecture: str = "P2P"):
        if architecture not in {"P2P", "HUB"}:
            raise ValueError("architecture must be P2P or HUB")
        self.directory = Path(directory).resolve()
        self.directory.mkdir(parents=True, exist_ok=True)
        self.seed_file = seed_file or ROOT / "data/seed_data.json"
        self.notification = notification
        self.architecture = architecture
        self.profile = f"{architecture.lower()}_{'4app' if notification else '3app'}"
        self.modules = dict(MODULES)
        self.endpoints = dict(ENDPOINTS)
        if notification:
            self.modules["notification"] = "services.notification.app:app"
            self.endpoints["notification"] = "/notifications"
        if architecture == "HUB":
            self.modules["hub"] = "hub.app:app"
            self.endpoints["hub"] = "/logs"
        self.processes = {}
        self.reservations = {}
        self.urls = {}
        self.exchanges = []
        self.client = httpx.Client(timeout=12, trust_env=False)
        self.cleanup = None

    def __enter__(self):
        try:
            for name in (*MODULES, "hub", "notification"):
                sock = socket.socket()
                if os.name == "nt":
                    sock.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
                sock.bind(("127.0.0.1", 0))
                self.reservations[name] = sock
                self.urls[name] = f"http://127.0.0.1:{sock.getsockname()[1]}"
            self.env = dict(os.environ, ARCH=self.architecture, ENABLE_NOTIFICATION="1" if self.notification else "0", DEMO_PROFILE=self.profile,
                            DEMO_DATA_DIR=str(self.directory), RUNTIME_DIR=str(self.directory),
                            SEED_FILE=str(self.seed_file), ACADEMIC_SEMESTERS="2026-1,2026-2",
                            TARGET_TIMEOUT_SECONDS="2", HUB_TARGET_TIMEOUT="2", HUB_TIMEOUT_SECONDS="8",
                            PYTHONIOENCODING="utf-8", PYTHONUTF8="1")
            for name, url in self.urls.items():
                self.env.update({f"{name.upper()}_URL": url, f"{name.upper()}_BASE_URL": url})
            for name in self.modules:
                self.env[f"{name.upper()}_DB_PATH"] = str(self.directory / f"{name}.db")
            self.env["HUB_LOG_DB_PATH"] = str(self.directory / "hub_logs.db")
            order = ["lms", "finance"] + (["notification"] if self.notification else [])
            order += (["hub"] if self.architecture == "HUB" else []) + ["academic"]
            for name in order:
                self.start_service(name)
            return self
        except BaseException:
            self.__exit__(*sys.exc_info())
            raise

    def start_service(self, name):
        reservation = self.reservations.pop(name, None)
        if reservation:
            reservation.close()
        port = int(self.urls[name].rsplit(":", 1)[1])
        command = [sys.executable, "-m", "uvicorn", self.modules[name]]
        if name == "finance":
            command.append("--factory")
        command += ["--host", "127.0.0.1", "--port", str(port)]
        # POSIX children inherit the owning pytest session so a CLI timeout can clean its group.
        options = {"creationflags": subprocess.CREATE_NO_WINDOW | subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == "nt" else {}
        with (self.directory / f"{name}.log").open("ab") as log:
            proc = subprocess.Popen(command, cwd=ROOT, env=self.env, stdout=log, stderr=subprocess.STDOUT, **options)
        self.processes[name] = proc
        deadline = time.monotonic() + 15
        while time.monotonic() < deadline and proc.poll() is None:
            try:
                response = self.client.get(self.urls[name] + "/health", timeout=.5)
                if response.status_code == 200 and response.json().get("service") == name:
                    return
            except httpx.RequestError:
                pass
            time.sleep(.05)
        raise RuntimeError(f"{name} did not start: " + (self.directory / f"{name}.log").read_text(encoding="utf-8", errors="replace"))

    def stop_service(self, name):
        proc = self.processes[name]
        if proc.poll() is None:
            proc.terminate()  # Popen's own process handle; no broad taskkill or stale PID lookup.
            try:
                proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait(timeout=5)
        assert proc.poll() is not None, f"{name} still running"
        del self.processes[name]

    def request(self, method, service, path, payload=None, params=None):
        response = self.client.request(method, self.urls[service] + path, json=payload, params=params)
        self.exchanges.append({"method": method, "service": service, "path": path, "params": params,
                               "request": payload, "http_status": response.status_code, "response": response.json()})
        return response

    def snapshot(self, **params):
        result = {}
        for name, endpoint in self.endpoints.items():
            response = self.request("GET", name, endpoint, params=params or None)
            assert response.status_code == 200, response.text
            result[name] = response.json()["items"]
        return result

    def __exit__(self, *_):
        self.client.close()
        failures = []
        for name in list(reversed(self.processes)):
            try:
                self.stop_service(name)
            except Exception as exc:
                failures.append(str(exc))
        for reservation in self.reservations.values():
            reservation.close()
        self.reservations.clear()
        self.cleanup = {"processes_exited": not self.processes, "errors": failures}
        if failures:
            raise RuntimeError("; ".join(failures))


def write_case(cluster, case_name, request, response, before, after, **details):
    """Called only after business assertions and verified process teardown succeed."""
    configured = os.environ.get("TV1_EVIDENCE_DIR")
    if not configured:
        return
    output = Path(configured).resolve() / case_name
    output.mkdir(parents=True, exist_ok=True)
    data = dict(case=case_name, status="passed", profile=cluster.profile, urls=cluster.urls,
                request=request, response={"http_status": response.status_code, "body": response.json()},
                before=before, after=after, cleanup=cluster.cleanup, details=details, exchanges=cluster.exchanges)
    for key in ("request", "response", "before", "after"):
        (output / f"{key}.json").write_text(json.dumps(data[key], ensure_ascii=False, indent=2), encoding="utf-8")
    (output / "case.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    (output / "logs.txt").write_text("\n".join(f"=== {p.name} ===\n{p.read_text(encoding='utf-8', errors='replace')}" for p in sorted(cluster.directory.glob("*.log"))), encoding="utf-8")
