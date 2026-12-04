"""Negative controller checks; mock data stays in pytest temp, not demo evidence."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import xml.etree.ElementTree as ET

import pytest

spec = importlib.util.spec_from_file_location("tv1_delivery_under_test", Path(__file__).resolve().parents[1] / "tools/verify_tv1_delivery.py")
verifier = importlib.util.module_from_spec(spec)
spec.loader.exec_module(verifier)


def junit(path, required=False, skipped=False):
    root = ET.Element("testsuite")
    names = [(module, name) for module, cases in verifier.REQUIRED_SUITE_CASES.items() for name in cases] if required else [("test_placeholder", f"dummy_{n}") for n in range(200)]
    for module, name in names:
        case = ET.SubElement(root, "testcase", classname=f"tests.{module}", name=name)
        if skipped:
            ET.SubElement(case, "skipped")
    ET.ElementTree(root).write(path, encoding="utf-8")


def test_large_green_suite_without_required_cases_is_rejected(tmp_path):
    path = tmp_path / "suite.xml"
    junit(path)
    with pytest.raises(ValueError, match="Missing required suite cases"):
        verifier.validate_suite_report(path)


def test_required_case_names_are_checked_from_junit(tmp_path):
    path = tmp_path / "suite.xml"
    junit(path, required=True)
    assert verifier.validate_suite_report(path)["required_cases_present"] is True


def test_missing_parameterized_course_case_is_rejected(tmp_path):
    path = tmp_path / "suite.xml"
    junit(path, required=True)
    tree = ET.parse(path)
    root = tree.getroot()
    missing = next(case for case in root if case.get("name") == "test_p2p_three_real_apps_and_invoice[2]")
    root.remove(missing)
    tree.write(path, encoding="utf-8")
    with pytest.raises(ValueError, match=r"invoice\[2\]"):
        verifier.validate_suite_report(path)


def test_missing_hub_extension_suite_case_is_rejected(tmp_path):
    path = tmp_path / "suite.xml"
    junit(path, required=True)
    tree = ET.parse(path)
    root = tree.getroot()
    root.remove(next(c for c in root if c.get("name") == "test_tc04_hub_4app_extension"))
    tree.write(path, encoding="utf-8")
    with pytest.raises(ValueError, match="test_tc04_hub_4app_extension"):
        verifier.validate_suite_report(path)


@pytest.mark.parametrize("kind", ["empty", "skipped"])
def test_empty_or_skipped_suite_is_rejected(tmp_path, kind):
    path = tmp_path / "suite.xml"
    if kind == "empty":
        path.write_text("<testsuite/>", encoding="utf-8")
    else:
        junit(path, required=True, skipped=True)
    with pytest.raises(ValueError, match="no failure/error/skip"):
        verifier.validate_suite_report(path)


@pytest.mark.parametrize("startup_failure", [False, True])
def test_failed_http_case_preserves_exchanges_and_cleanup(tmp_path, monkeypatch, startup_failure):
    class Cluster:
        profile = "controller_fixture"
        urls = {}
        def __init__(self, directory):
            self.cleanup = None
            self.exchanges = []
            directory.mkdir(parents=True)
            (directory / "service.log").write_text("fixture log", encoding="utf-8")
        def __enter__(self):
            if startup_failure:
                self.cleanup = {"processes_exited": True, "errors": []}
                raise RuntimeError("fixture startup failed")
            return self
        def __exit__(self, *_):
            self.cleanup = {"processes_exited": True, "errors": []}
    def action(cluster):
        cluster.exchanges.append({"http_status": 502, "response": {"error": "fixture"}})
        raise RuntimeError("fixture request failed")
    monkeypatch.setattr(verifier, "case_specifications", lambda: [("failed_fixture", Cluster, action)])
    with pytest.raises(RuntimeError, match="fixture"):
        verifier.real_cases(tmp_path)
    case = json.loads((tmp_path / "http_cases/failed_fixture/case.json").read_text(encoding="utf-8"))
    assert case["status"] == "failed"
    assert case["cleanup"]["processes_exited"] is True
    assert case["error"]["type"] == "RuntimeError"
    assert len(case["exchanges"]) == (0 if startup_failure else 1)
    assert (tmp_path / "http_cases/failed_fixture/logs.txt").read_text(encoding="utf-8").endswith("fixture log")
    assert json.loads((tmp_path / "http_cases.json").read_text(encoding="utf-8"))[0]["status"] == "failed"


def main_fixture(tmp_path, monkeypatch):
    output = tmp_path / "output"
    monkeypatch.setattr(sys, "argv", ["verify_tv1_delivery.py", "--output", str(output), "--skip-pytest"])
    monkeypatch.setattr(verifier, "source_hashes", lambda: {"fixture.py": "unchanged"})
    monkeypatch.setattr(verifier.importlib.metadata, "version", lambda _: "fixture")
    return output


def test_missing_http_case_cannot_be_reported_as_passed(tmp_path, monkeypatch):
    output = main_fixture(tmp_path, monkeypatch)
    monkeypatch.setattr(verifier, "real_cases", lambda _: [{"case": "p2p_3app", "status": "passed"}])
    assert verifier.main() == 1
    report = json.loads((output / "run.json").read_text(encoding="utf-8"))
    assert report["status"] == "failed" and "missing" in report["error"]["message"]


def test_http_only_run_does_not_claim_full_suite_passed(tmp_path, monkeypatch):
    output = main_fixture(tmp_path, monkeypatch)
    monkeypatch.setattr(verifier, "real_cases", lambda _: [{"case": name, "status": "passed"} for name in verifier.REQUIRED_HTTP_CASES])
    assert verifier.main() == 0
    report = json.loads((output / "run.json").read_text(encoding="utf-8"))
    assert report["status"] == "http_checks_passed_pytest_not_run"
    assert report["pytest"] == {"status": "not_run"}


def test_setup_error_still_writes_failed_run(tmp_path, monkeypatch):
    output = main_fixture(tmp_path, monkeypatch)
    def unavailable(_):
        raise RuntimeError("fixture dependency unavailable")
    monkeypatch.setattr(verifier.importlib.metadata, "version", unavailable)
    assert verifier.main() == 1
    report = json.loads((output / "run.json").read_text(encoding="utf-8"))
    assert report["status"] == "failed" and report["error"]["message"] == "fixture dependency unavailable"


def test_timeout_diagnostics_are_preserved(tmp_path, monkeypatch):
    def timeout(*_):
        raise subprocess.TimeoutExpired(["fixture"], 360, output="child output", stderr="child diagnostic")
    monkeypatch.setattr(verifier, "run_command", timeout)
    with pytest.raises(subprocess.TimeoutExpired):
        verifier.pytest_suite(tmp_path)
    log = (tmp_path / "pytest.txt").read_text(encoding="utf-8")
    assert "child output" in log and "child diagnostic" in log and "Timeout" in log


def port_probe_fixture(monkeypatch, results):
    observations = []
    class Probe:
        def __enter__(self):
            return self
        def __exit__(self, *_):
            pass
        def settimeout(self, _):
            pass
        def connect_ex(self, address):
            observations.append(address)
            return next(results)
    monkeypatch.setattr(verifier.socket, "socket", Probe)
    monkeypatch.setattr(verifier.time, "sleep", lambda _: None)
    return observations


def test_teardown_waits_for_delayed_port_release(monkeypatch):
    observations = port_probe_fixture(monkeypatch, iter([0, 111]))
    verifier.verify_closed_ports({"hub": "http://127.0.0.1:8000"})
    assert observations == [("127.0.0.1", 8000)] * 2


def test_teardown_rejects_port_that_remains_open(monkeypatch):
    port_probe_fixture(monkeypatch, iter([0]))
    with pytest.raises(RuntimeError, match="still listening"):
        verifier.verify_closed_ports({"hub": "http://127.0.0.1:8000"}, timeout=0)
