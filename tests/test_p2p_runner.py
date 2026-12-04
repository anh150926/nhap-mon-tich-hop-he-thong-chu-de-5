"""Controller regressions using fake child results; not application/E2E evidence."""
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest

import run_p2p_baseline as runner


@pytest.fixture
def runner_project(tmp_path, monkeypatch):
    root = tmp_path / "project"
    for name in ("requirements.txt", ".env.example", "docs/API_CONTRACT.md"):
        target = root / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("fixture", encoding="utf-8")
    monkeypatch.setattr(runner, "ROOT", root)
    monkeypatch.setattr(runner.shutil, "which", lambda _: None)
    return root


def fake_success(root, command):
    output = Path(command[command.index("--junitxml") + 1]).parent
    (output / "pytest.xml").write_text('<testsuites><testsuite><testcase name="controller-fixture"/></testsuite></testsuites>', encoding="utf-8")
    return output


def test_child_failure_still_writes_failed_report(runner_project, monkeypatch, tmp_path):
    monkeypatch.setattr(runner, "run_command", lambda command, *_: subprocess.CompletedProcess(command, 2, "child failed", "diagnostic"))
    output = tmp_path / "failed-run"
    assert runner.main(["--output", str(output)]) == 1
    report = json.loads((output / "run.json").read_text(encoding="utf-8"))
    assert report["status"] == "failed" and report["pytest"]["exit_code"] == 2
    assert "child failed" in (output / "pytest.txt").read_text(encoding="utf-8")
    assert report["source_unchanged_during_run"] is True


def test_green_pytest_without_case_evidence_is_rejected(runner_project, monkeypatch, tmp_path):
    def run(command, *_):
        fake_success(runner_project, command)
        return subprocess.CompletedProcess(command, 0, "passed", "")
    monkeypatch.setattr(runner, "run_command", run)
    output = tmp_path / "incomplete"
    assert runner.main(["--output", str(output)]) == 1
    report = json.loads((output / "run.json").read_text(encoding="utf-8"))
    assert report["status"] == "failed" and report["stage"] == "evidence_validation"
    assert "Missing required evidence" in report["error"]["message"]


def test_missing_newman_is_not_reported_as_postman_pass(runner_project, monkeypatch, tmp_path):
    def run(command, *_):
        output = fake_success(runner_project, command)
        for name in runner.REQUIRED_CASES["baseline"]:
            case = output / name / "case.json"
            case.parent.mkdir(parents=True, exist_ok=True)
            case.write_text(json.dumps(dict(status="passed", profile="p2p_3app", cleanup=dict(processes_exited=True, errors=[]))), encoding="utf-8")
        return subprocess.CompletedProcess(command, 0, "controller fixture", "")
    monkeypatch.setattr(runner, "run_command", run)
    output = tmp_path / "without-newman"
    assert runner.main(["--output", str(output)]) == 0
    report = json.loads((output / "run.json").read_text(encoding="utf-8"))
    assert report["status"] == "pytest_passed_newman_not_run_pending_review"
    assert report["newman"]["status"] == "not_run"


def test_invalid_baseline_fails_before_creating_output(runner_project, tmp_path):
    anchor = tmp_path / "bad-baseline"
    anchor.mkdir()
    (anchor / "run.json").write_text('{"snapshot_sha256":"incorrect"}', encoding="utf-8")
    (anchor / "source_snapshot.zip").write_bytes(b"not the claimed archive")
    output = tmp_path / "must-not-exist"
    with pytest.raises(SystemExit) as exc:
        runner.main(["--phase", "extension", "--baseline-dir", str(anchor), "--output", str(output)])
    assert exc.value.code == 2 and not output.exists()


def test_windows_npm_shim_resolves_to_js_without_shell(tmp_path):
    shim = tmp_path / "newman.cmd"
    shim.write_text("shim", encoding="utf-8")
    script = tmp_path / "node_modules/newman/bin/newman.js"
    script.parent.mkdir(parents=True)
    script.write_text("fixture", encoding="utf-8")
    node = tmp_path / "node.exe"
    node.write_text("fixture", encoding="utf-8")
    assert runner.newman_prefix(str(shim), str(node)) == [str(node.resolve()), str(script.resolve())]


def test_timeout_stops_owned_child_and_preserves_output():
    with pytest.raises(subprocess.TimeoutExpired) as exc:
        runner.run_command([sys.executable, "-c", 'import time; print("started", flush=True); time.sleep(10)'], os.environ.copy(), .5)
    assert "started" in exc.value.output
