"""TV2/E2EH: real Hub-and-Spoke baseline (3 apps), TC-09/Hub and real LOG01 verification."""
from contextlib import AbstractContextManager
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import time

import httpx
import pytest

ROOT = Path(__file__).resolve().parents[1]
CASES = json.loads((ROOT / "data/test_cases.json").read_text(encoding="utf-8"))

HUB_MODULES = {
    "lms": "services.lms.app:app",
    "finance": "services.finance.app:create_app",
    "hub": "hub.app:app",
    "academic": "services.academic.app:app",
}
HUB_ENDPOINTS = {
    "academic": "/registrations",
    "lms": "/enrollments",
    "finance": "/invoices",
    "hub": "/logs",
}


class HubCluster(AbstractContextManager):
    def __init__(self, directory: Path, seed_file: Path | None = None):
        self.directory = Path(directory).resolve()
        self.directory.mkdir(parents=True, exist_ok=True)
        self.seed_file = seed_file or ROOT / "data/seed_data.json"
        self.profile = "hub_3app"
        self.processes = {}
        self.reservations = {}
        self.urls = {}
        self.exchanges = []
        self.client = httpx.Client(timeout=12, trust_env=False)
        self.cleanup = None

    def __enter__(self):
        try:
            for name in (*HUB_MODULES, "notification"):
                sock = socket.socket()
                if os.name == "nt":
                    sock.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
                sock.bind(("127.0.0.1", 0))
                self.reservations[name] = sock
                self.urls[name] = f"http://127.0.0.1:{sock.getsockname()[1]}"

            self.env = dict(
                os.environ,
                ARCH="HUB",
                ENABLE_NOTIFICATION="0",
                DEMO_PROFILE=self.profile,
                DEMO_DATA_DIR=str(self.directory),
                RUNTIME_DIR=str(self.directory),
                SEED_FILE=str(self.seed_file),
                ACADEMIC_SEMESTERS="2026-1,2026-2",
                TARGET_TIMEOUT_SECONDS="2",
                HUB_TARGET_TIMEOUT="2",
                HUB_TIMEOUT_SECONDS="8",
                PYTHONIOENCODING="utf-8",
                PYTHONUTF8="1",
            )
            for name, url in self.urls.items():
                self.env[f"{name.upper()}_URL"] = url
                self.env[f"{name.upper()}_BASE_URL"] = url
            for name in ("academic", "lms", "finance"):
                self.env[f"{name.upper()}_DB_PATH"] = str(self.directory / f"{name}.db")
            self.env["HUB_LOG_DB_PATH"] = str(self.directory / "hub_logs.db")

            for name in ("lms", "finance", "hub", "academic"):
                self.start_service(name)
            return self
        except BaseException:
            self.__exit__(*sys.exc_info())
            raise

    def start_service(self, name: str):
        reservation = self.reservations.pop(name, None)
        if reservation:
            reservation.close()
        port = int(self.urls[name].rsplit(":", 1)[1])
        command = [sys.executable, "-m", "uvicorn", HUB_MODULES[name]]
        if name == "finance":
            command.append("--factory")
        command += ["--host", "127.0.0.1", "--port", str(port)]
        options = (
            {"creationflags": subprocess.CREATE_NO_WINDOW | subprocess.CREATE_NEW_PROCESS_GROUP}
            if os.name == "nt"
            else {}
        )
        with (self.directory / f"{name}.log").open("ab") as log:
            proc = subprocess.Popen(
                command, cwd=ROOT, env=self.env, stdout=log, stderr=subprocess.STDOUT, **options
            )
        self.processes[name] = proc
        deadline = time.monotonic() + 15
        while time.monotonic() < deadline and proc.poll() is None:
            try:
                response = self.client.get(self.urls[name] + "/health", timeout=0.5)
                if response.status_code == 200 and response.json().get("service") in (name, "integration_hub"):
                    return
            except httpx.RequestError:
                pass
            time.sleep(0.05)
        log_text = (self.directory / f"{name}.log").read_text(encoding="utf-8", errors="replace")
        raise RuntimeError(f"{name} did not start: {log_text}")

    def stop_service(self, name: str):
        proc = self.processes[name]
        if proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait(timeout=5)
        assert proc.poll() is not None, f"{name} still running"
        del self.processes[name]

    def request(self, method: str, service: str, path: str, payload=None, params=None):
        response = self.client.request(method, self.urls[service] + path, json=payload, params=params)
        self.exchanges.append(
            {
                "method": method,
                "service": service,
                "path": path,
                "params": params,
                "request": payload,
                "http_status": response.status_code,
                "response": response.json(),
            }
        )
        return response

    def snapshot(self, services=None, **params):
        result = {}
        targets = services or tuple(HUB_ENDPOINTS.keys())
        for name in targets:
            response = self.request("GET", name, HUB_ENDPOINTS[name], params=params or None)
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


def write_hub_case(cluster, case_name, request, response, before, after, **details):
    """Persist evidence only when TV2_EVIDENCE_DIR is explicitly set."""
    configured = os.environ.get("TV2_EVIDENCE_DIR")
    if not configured:
        return
    output = Path(configured).resolve() / case_name
    output.mkdir(parents=True, exist_ok=True)
    data = dict(
        case=case_name,
        status="passed",
        profile=cluster.profile,
        urls=cluster.urls,
        request=request,
        response={"http_status": response.status_code, "body": response.json()},
        before=before,
        after=after,
        cleanup=cluster.cleanup,
        details=details,
        exchanges=cluster.exchanges,
    )
    for key in ("request", "response", "before", "after"):
        (output / f"{key}.json").write_text(json.dumps(data[key], ensure_ascii=False, indent=2), encoding="utf-8")
    (output / "case.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    (output / "logs.txt").write_text(
        "\n".join(
            f"=== {p.name} ===\n{p.read_text(encoding='utf-8', errors='replace')}"
            for p in sorted(cluster.directory.glob("*.log"))
        ),
        encoding="utf-8",
    )


@pytest.mark.parametrize("index", [0, 1, 2])
def test_hub_three_real_apps_and_invoice_and_logs(tmp_path, index):
    case = CASES["valid_registrations"][index]
    request, expected = case["request"], case["expected"]
    with HubCluster(tmp_path / "hub") as cluster:
        before = cluster.snapshot()
        assert all(not rows for rows in before.values())

        response = cluster.request("POST", "academic", "/registrations", request)
        assert response.status_code == 201, response.text
        body = response.json()
        assert body["integration_status"] == "SUCCESS"
        assert [(d["target"], d["status"], d["http_status"]) for d in body["deliveries"]] == [
            ("lms", "SUCCESS", 201),
            ("finance", "SUCCESS", 201),
        ]
        assert all(d["error"] is None for d in body["deliveries"])

        after = cluster.snapshot(event_id=body["event_id"])
        assert len(after["academic"]) == len(after["lms"]) == len(after["finance"]) == 1
        assert len(after["hub"]) == 2

        academic, lms, finance = after["academic"][0], after["lms"][0], after["finance"][0]
        for record in (academic, lms, finance):
            assert record["event_id"] == body["event_id"]
            assert record["registration_id"] == body["registration_id"]
        assert academic["integration_status"] == "SUCCESS"
        assert academic["student_id"] == lms["learner_code"] == finance["payer_id"] == request["student_id"]
        assert academic["course_code"] == lms["class_id"] == finance["course_ref"] == request["course_code"]
        assert academic["semester"] == lms["semester"] == finance["semester"] == request["semester"]
        assert lms["full_name"] == expected["student_name"] and lms["status"] == "ENROLLED"
        for key in ("credits", "unit_price", "amount", "currency"):
            assert finance[key] == expected[key]
        assert finance["status"] == "CREATED"

        hub_logs = {(row["target"], row["status"], row["http_status"]) for row in after["hub"]}
        assert hub_logs == {("lms", "SUCCESS", 201), ("finance", "SUCCESS", 201)}
        assert all(row["event_id"] == body["event_id"] for row in after["hub"])

        by_registration = cluster.snapshot(
            services=("academic", "lms", "finance"), registration_id=body["registration_id"]
        )
        assert by_registration == {k: after[k] for k in ("academic", "lms", "finance")}

    write_hub_case(cluster, f"TC-02/{case['case_id']}", request, response, before, after, relations=3)


def test_hub_invalid_and_duplicate_do_not_dispatch(tmp_path):
    request = CASES["valid_registrations"][0]["request"]
    with HubCluster(tmp_path / "hub") as cluster:
        created = cluster.request("POST", "academic", "/registrations", request)
        assert created.status_code == 201 and created.json()["integration_status"] == "SUCCESS"
        before = cluster.snapshot()

        # Duplicate registration at Academic -> 409, no extra LMS/Finance/Hub logs
        response = cluster.request("POST", "academic", "/registrations", request)
        assert response.status_code == 409
        assert response.json()["error"]["code"] == "REGISTRATION_EXISTS"
        assert response.json()["event_id"] == created.json()["event_id"]
        assert cluster.snapshot() == before

        # Invalid inputs at Academic -> 422, no persisted changes
        invalid_requests = [case["request"] for case in CASES["invalid_registrations"]]
        invalid_requests += [dict(request, credits=3), dict(request, amount=1), dict(request, student_id=True)]
        results = []
        for invalid in invalid_requests:
            result = cluster.request("POST", "academic", "/registrations", invalid)
            assert result.status_code == 422, (invalid, result.text)
            assert result.json()["error"]["code"] == "VALIDATION_ERROR"
            assert cluster.snapshot() == before, "Invalid input/duplicate caused persisted changes"
            results.append({"request": invalid, "http_status": result.status_code, "body": result.json()})

        # Invalid canonical event sent directly to Hub -> rejected before calling targets
        direct_bad_event = {
            "event_id": "evt-bad-direct-01",
            "event_type": "COURSE_REGISTERED",
            "registration_id": "reg-bad-direct-01",
            "student_id": "SV001",
            "student_name": "Nguyen Van An",
            "course_code": "THHT01",
            "credits": 0,
            "semester": "2026-1",
            "notification_recipient": "",
        }
        direct_res = cluster.request("POST", "hub", "/events/register", direct_bad_event)
        assert direct_res.status_code == 422
        assert cluster.snapshot() == before
        after = cluster.snapshot()

    write_hub_case(
        cluster,
        "TC-09/hub",
        request,
        response,
        before,
        after,
        invalid_results=results,
        direct_hub_rejection={"http_status": direct_res.status_code, "body": direct_res.json()},
    )


def test_hub_persisted_results_and_logs_survive_restart(tmp_path):
    request = CASES["valid_registrations"][0]["request"]
    with HubCluster(tmp_path / "hub") as cluster:
        response = cluster.request("POST", "academic", "/registrations", request)
        assert response.status_code == 201 and response.json()["integration_status"] == "SUCCESS"
        event_id = response.json()["event_id"]
        before = cluster.snapshot(event_id=event_id)
        assert len(before["hub"]) == 2

        for name in ("academic", "hub", "lms", "finance"):
            cluster.stop_service(name)
            cluster.start_service(name)

        after = cluster.snapshot(event_id=event_id)
        assert before == after
        assert cluster.request("POST", "academic", "/registrations", request).status_code == 409
        assert cluster.snapshot(event_id=event_id) == after

    write_hub_case(cluster, "persistence", request, response, before, after)


def test_hub_missing_price_returns_partial_and_logs_both_targets(tmp_path):
    seed = json.loads((ROOT / "data/seed_data.json").read_text(encoding="utf-8"))
    seed["tuition_rates"] = [
        rate for rate in seed["tuition_rates"] if (rate["course_code"], rate["semester"]) != ("THHT01", "2026-2")
    ]
    seed_file = tmp_path / "missing-price.json"
    seed_file.write_text(json.dumps(seed, ensure_ascii=False), encoding="utf-8")
    request = dict(student_id="SV001", course_code="THHT01", semester="2026-2")

    with HubCluster(tmp_path / "hub", seed_file) as cluster:
        before = cluster.snapshot()
        response = cluster.request("POST", "academic", "/registrations", request)
        assert response.status_code == 200
        body = response.json()
        assert body["integration_status"] == "PARTIAL"
        assert [(d["target"], d["status"]) for d in body["deliveries"]] == [("lms", "SUCCESS"), ("finance", "FAILED")]
        assert body["deliveries"][1]["http_status"] == 422
        assert body["deliveries"][1]["error"] == "PRICE_NOT_FOUND"

        after = cluster.snapshot(event_id=body["event_id"])
        assert len(after["academic"]) == len(after["lms"]) == 1 and after["finance"] == []
        assert after["academic"][0]["integration_status"] == "PARTIAL"
        assert len(after["hub"]) == 2
        assert {(row["target"], row["status"]) for row in after["hub"]} == {
            ("lms", "SUCCESS"),
            ("finance", "FAILED"),
        }

    write_hub_case(cluster, "missing_price", request, response, before, after)