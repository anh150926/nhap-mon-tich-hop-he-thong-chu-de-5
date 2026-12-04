"""Artifact integrity and failed-check handling, not business evidence."""
import hashlib
import json
from pathlib import Path
import stat
import sys
import subprocess
from zipfile import ZipFile, ZipInfo

import pytest

from tools.verify_package import inspect_archive, verify
from tools.delivery_contract import HTTP_PROFILES, REQUIRED_SUITE_CASES, source_hashes, validate_delivery_evidence


def artifact(tmp_path, *, change=None, extra=None, accepted=False):
    files = {"README.md": b"readme", "requirements.txt": b"pytest",
             "plan/IMPLEMENTATION_PLAN.csv": b"plan", "tools/verify_tv1_delivery.py": b"pass",
             "runtime/README.md": b"runtime guide"}
    manifest = {"kind": "draft", "final_acceptance": accepted, "blockers": ["EXTH pending"],
                "sha256": {name: hashlib.sha256(data).hexdigest() for name, data in files.items()}}
    if change:
        files[change] = b"tampered"
    path = tmp_path / "draft.zip"
    with ZipFile(path, "w") as archive:
        for name, body in files.items():
            archive.writestr("chu_de_05/" + name, body)
        archive.writestr("chu_de_05/PACKAGING_MANIFEST.json", json.dumps(manifest))
        if extra:
            archive.writestr(extra, b"extra")
    return path


def test_archive_only_does_not_claim_execution_or_acceptance(tmp_path):
    result = verify(artifact(tmp_path), tmp_path / "output", Path(sys.executable))
    assert result["status"] == "archive_verified_checks_not_run"
    assert result["extraction_hashes_match"]
    assert result["artifact"]["blockers"] == ["EXTH pending"]
    assert not result["final_acceptance"] and not result["submitted"]
    assert not result["group_m05_accepted"] and "pytest" not in result


def test_tampered_member_is_rejected(tmp_path):
    with pytest.raises(ValueError, match="hash mismatch"):
        inspect_archive(artifact(tmp_path, change="README.md"))


@pytest.mark.parametrize("extra", ["chu_de_05/../escape.py", "C:/outside.py", "chu_de_05/..\\escape.py"])
def test_unsafe_paths_are_rejected(tmp_path, extra):
    with pytest.raises(ValueError, match="Unsafe archive path"):
        inspect_archive(artifact(tmp_path, extra=extra))


def test_unmanifested_member_is_rejected(tmp_path):
    with pytest.raises(ValueError, match="differ from manifest"):
        inspect_archive(artifact(tmp_path, extra="chu_de_05/extra.py"))


def test_case_collision_is_rejected_on_all_platforms(tmp_path):
    with pytest.raises(ValueError, match="case-colliding"):
        inspect_archive(artifact(tmp_path, extra="chu_de_05/readme.MD"))


def test_symlink_member_is_rejected(tmp_path):
    path = artifact(tmp_path)
    info = ZipInfo("chu_de_05/link.py")
    info.external_attr = (stat.S_IFLNK | 0o777) << 16
    with ZipFile(path, "a") as archive:
        archive.writestr(info, "../../outside")
    with pytest.raises(ValueError, match="symlink"):
        inspect_archive(path)


def test_local_database_is_rejected(tmp_path):
    with pytest.raises(ValueError, match="Local data"):
        inspect_archive(artifact(tmp_path, extra="chu_de_05/data/academic.db"))


def test_false_acceptance_is_rejected(tmp_path):
    with pytest.raises(ValueError, match="acceptance flag"):
        inspect_archive(artifact(tmp_path, accepted=True))


def test_failed_venv_check_keeps_failure_report(tmp_path, monkeypatch):
    def fail(*args, **kwargs):
        raise RuntimeError("venv command failed")
    monkeypatch.setattr("tools.verify_package.run_checked", fail)
    with pytest.raises(RuntimeError, match="venv command failed"):
        verify(artifact(tmp_path), tmp_path / "result", Path(sys.executable), run_checks=True)
    report = json.loads((tmp_path / "result/verification.json").read_text(encoding="utf-8"))
    assert report["status"] == "failed" and not report["final_acceptance"]
    assert "pytest" not in report


def test_existing_output_is_preserved(tmp_path):
    output = tmp_path / "result"
    output.mkdir()
    (output / "verification.json").write_text("keep", encoding="utf-8")
    with pytest.raises(ValueError, match="new empty"):
        verify(artifact(tmp_path), output, Path(sys.executable))
    assert (output / "verification.json").read_text(encoding="utf-8") == "keep"


def valid_evidence(project, output):
    """Controller fixture only; it is never used as real business evidence."""
    import xml.etree.ElementTree as ET
    project.mkdir(parents=True, exist_ok=True)
    (project / "requirements.txt").write_text("pytest", encoding="utf-8")
    (project / ".env.example").write_text("ARCH=P2P", encoding="utf-8")
    output.mkdir(parents=True, exist_ok=True)
    suite = ET.Element("testsuite")
    for module, names in REQUIRED_SUITE_CASES.items():
        for name in names:
            ET.SubElement(suite, "testcase", classname=module, name=name)
    ET.ElementTree(suite).write(output / "full_suite.xml")
    cases = []
    for name, profile in HTTP_PROFILES.items():
        record = dict(case=name, profile=profile, status="passed", error=None,
                      cleanup={"processes_exited": True, "errors": []})
        cases.append(record)
        folder = output / "http_cases" / name
        folder.mkdir(parents=True)
        (folder / "case.json").write_text(json.dumps(dict(record, ports_closed=True)), encoding="utf-8")
    report = dict(status="technical_checks_passed", source_unchanged_during_run=True, hub_4app_tested=True, source_sha256=source_hashes(project),
                  pytest=dict(passed=len(suite), failed=0, skipped=0, required_cases_present=True), http_cases=cases)
    (output / "run.json").write_text(json.dumps(report), encoding="utf-8")
    return report


def test_evidence_summary_is_reconciled_with_receipts_and_source(tmp_path):
    project, output = tmp_path / "source", tmp_path / "proof"
    report = valid_evidence(project, output)
    validated = validate_delivery_evidence(project, output)
    assert validated["pytest"] == report["pytest"]
    assert validated["http_cases"] == 7 and validated["hub_4app_tested"] is True


@pytest.mark.parametrize("fault", ["missing_junit", "count", "missing_http", "missing_hub4", "hub4_flag", "duplicate_http", "missing_receipt", "port_open", "cleanup_error", "changed_source"])
def test_claimed_success_without_matching_evidence_is_rejected(tmp_path, fault):
    project, output = tmp_path / "source", tmp_path / "proof"
    report = valid_evidence(project, output)
    receipt_path = output / "http_cases/hub_3app/case.json"
    if fault == "missing_junit":
        (output / "full_suite.xml").unlink()
    elif fault == "count":
        report["pytest"]["passed"] += 1
    elif fault == "missing_http":
        report["http_cases"].pop()
    elif fault == "missing_hub4":
        report["http_cases"] = [c for c in report["http_cases"] if c["case"] != "hub_4app"]
    elif fault == "hub4_flag":
        report["hub_4app_tested"] = False
    elif fault == "duplicate_http":
        report["http_cases"][-1] = report["http_cases"][0]
    elif fault == "missing_receipt":
        receipt_path.unlink()
    elif fault in {"port_open", "cleanup_error"}:
        receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
        if fault == "port_open":
            receipt["ports_closed"] = False
        else:
            receipt["cleanup"]["errors"] = ["process remains"]
        receipt_path.write_text(json.dumps(receipt), encoding="utf-8")
    else:
        (project / "requirements.txt").write_text("changed", encoding="utf-8")
    (output / "run.json").write_text(json.dumps(report), encoding="utf-8")
    with pytest.raises((OSError, ValueError)):
        validate_delivery_evidence(project, output)


def test_outer_verifier_rejects_child_success_without_evidence(tmp_path, monkeypatch):
    def child(command, cwd, log, timeout):
        log.write_text("controller fixture", encoding="utf-8")
        if "tools/verify_tv1_delivery.py" in command:
            destination = Path(command[-1])
            destination.mkdir(parents=True)
            (destination / "run.json").write_text(json.dumps(dict(status="technical_checks_passed", source_unchanged_during_run=True)), encoding="utf-8")
    def listing(*args, **kwargs):
        kwargs["stdout"].write("[]")
    monkeypatch.setattr("tools.verify_package.run_checked", child)
    monkeypatch.setattr("tools.verify_package.subprocess.run", listing)
    with pytest.raises(FileNotFoundError):
        verify(artifact(tmp_path), tmp_path / "result", Path(sys.executable), run_checks=True)
    result = json.loads((tmp_path / "result/verification.json").read_text(encoding="utf-8"))
    assert result["status"] == "failed" and result["stage"] == "reconciling_evidence"


def test_changing_input_archive_during_verification_is_rejected(tmp_path, monkeypatch):
    archive = artifact(tmp_path)
    original = inspect_archive
    def inspect(snapshot):
        result = original(snapshot)
        archive.write_bytes(b"changed while verifying")
        return result
    monkeypatch.setattr("tools.verify_package.inspect_archive", inspect)
    with pytest.raises(ValueError, match="Input archive changed"):
        verify(archive, tmp_path / "result", Path(sys.executable))
    report = json.loads((tmp_path / "result/verification.json").read_text(encoding="utf-8"))
    assert report["status"] == "failed" and report["extraction_hashes_match"]


@pytest.mark.parametrize("extra", ["chu_de_05/a//b.py", "chu_de_05/a./b.py", "chu_de_05/a /b.py"])
def test_windows_normalized_aliases_are_rejected(tmp_path, extra):
    with pytest.raises(ValueError, match="Unsafe archive path"):
        inspect_archive(artifact(tmp_path, extra=extra))


def test_missing_manifest_has_clear_failure_record(tmp_path):
    path = tmp_path / "bad.zip"
    with ZipFile(path, "w") as archive:
        archive.writestr("chu_de_05/README.md", "readme")
    with pytest.raises(ValueError, match="Missing packaging manifest"):
        verify(path, tmp_path / "result", Path(sys.executable))
    report = json.loads((tmp_path / "result/verification.json").read_text(encoding="utf-8"))
    assert report["status"] == "failed" and report["stage"] == "archive_snapshot"


def test_command_start_failure_keeps_diagnostic_log(tmp_path, monkeypatch):
    from tools.verify_package import run_checked
    def fail(*args, **kwargs):
        raise OSError("cannot start")
    monkeypatch.setattr("tools.verify_package.subprocess.Popen", fail)
    with pytest.raises(OSError, match="cannot start"):
        run_checked(["missing-python"], tmp_path, tmp_path / "command.txt", 10)
    assert "cannot start" in (tmp_path / "command.txt").read_text(encoding="utf-8")


def test_timeout_keeps_output_even_when_cleanup_fails(tmp_path, monkeypatch):
    from tools.verify_package import run_checked
    class Process:
        pid = 123456
        killed = False
        def communicate(self, timeout):
            raise subprocess.TimeoutExpired(["controller fixture"], timeout, output=b"partial output")
        def kill(self):
            self.killed = True
    process = Process()
    monkeypatch.setattr("tools.verify_package.subprocess.Popen", lambda *args, **kwargs: process)
    def cleanup_failure(*args, **kwargs):
        raise OSError("cleanup fixture failure")
    monkeypatch.setattr("tools.verify_package.subprocess.run", cleanup_failure)
    if sys.platform != "win32":
        monkeypatch.setattr("os.killpg", cleanup_failure)
    with pytest.raises(TimeoutError):
        run_checked(["controller fixture"], tmp_path, tmp_path / "timeout.txt", 1)
    log = (tmp_path / "timeout.txt").read_text(encoding="utf-8")
    assert "partial output" in log and "cleanup fixture failure" in log and process.killed
