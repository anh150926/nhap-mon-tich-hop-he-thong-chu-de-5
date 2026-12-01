"""TV1: collect reproducible P2P evidence; original baseline and human reviews stay separate."""
import argparse
import difflib
from datetime import datetime, timezone, timedelta
import hashlib
from importlib.metadata import version
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import tempfile
import traceback
import xml.etree.ElementTree as ET
from zipfile import BadZipFile, ZipFile, ZIP_DEFLATED

from p2p_support import P2PCluster, ROOT

FOLDERS = ("common", "hub", "services", "scripts", "tests", "data", "postman", "tools")
REQUIRED_CASES = {
    "baseline": {"TC-01/TC-VALID-01", "TC-01/TC-VALID-02", "TC-01/TC-VALID-03", "TC-09/p2p", "persistence", "missing_price"},
    "extension": {"TC-03", "TC-06"},
}


def source_files(root):
    files = [path for folder in FOLDERS for path in (root / folder).rglob("*")
             if path.is_file() and path.suffix in (".py", ".json") and "__pycache__" not in path.parts]
    files += [root / name for name in ("requirements.txt", ".env.example", "docs/API_CONTRACT.md")]
    for path in files:
        if not path.resolve().is_relative_to(root.resolve()):
            raise ValueError(f"Source path leaves project: {path}")
    return sorted(files)


def validate_baseline(anchor):
    baseline = json.loads((anchor / "run.json").read_text(encoding="utf-8"))
    archive_path = anchor / "source_snapshot.zip"
    if baseline.get("phase", "baseline") != "baseline":
        raise ValueError("The before source must be a three-app baseline, not an extension run")
    if hashlib.sha256(archive_path.read_bytes()).hexdigest() != baseline["snapshot_sha256"]:
        raise ValueError("Before-baseline snapshot hash mismatch")
    with ZipFile(archive_path) as archive:
        for name, digest in baseline["source_sha256"].items():
            if hashlib.sha256(archive.read(name)).hexdigest() != digest:
                raise ValueError(f"Before-baseline member hash mismatch: {name}")
    return baseline


def newman_prefix(cli, node):
    if not cli:
        return None
    candidate = Path(shutil.which(cli) or cli).resolve()
    if not candidate.is_file():
        raise ValueError(f"Newman was not found: {cli}")
    if candidate.suffix.lower() in (".cmd", ".bat"):
        # npm shim on Windows: invoke its JS entry directly, without shell quoting.
        candidates = [candidate.parent / "node_modules/newman/bin/newman.js",
                      candidate.parent.parent / "newman/bin/newman.js"]
        candidate = next((path for path in candidates if path.is_file()), None)
        if candidate is None:
            raise ValueError("Provide --newman-cli <newman.js> --node <node.exe> for this npm shim")
    if candidate.suffix.lower() == ".js":
        node_path = Path(shutil.which(node) or node).resolve() if node else None
        if node_path is None or not node_path.is_file():
            raise ValueError("A Node executable is required for newman.js")
        return [str(node_path), str(candidate)]
    return [str(candidate)]


def run_command(command, env, timeout):
    options = {"creationflags": subprocess.CREATE_NO_WINDOW | subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == "nt" else {"start_new_session": True}
    proc = subprocess.Popen(command, cwd=ROOT, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            encoding="utf-8", errors="replace", **options)
    try:
        stdout, stderr = proc.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        # Stop the owned command tree before the parent PID disappears.
        if proc.poll() is None:
            if os.name == "nt":
                subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"], capture_output=True,
                               timeout=10, creationflags=subprocess.CREATE_NO_WINDOW)
            else:
                os.killpg(proc.pid, signal.SIGKILL)
        if proc.poll() is None:
            proc.kill()
        stdout, stderr = proc.communicate(timeout=10)
        raise subprocess.TimeoutExpired(command, timeout, output=stdout, stderr=stderr)
    return subprocess.CompletedProcess(command, proc.returncode, stdout, stderr)


def validate_case_evidence(output, phase):
    cases = {path.parent.relative_to(output).as_posix(): json.loads(path.read_text(encoding="utf-8"))
             for path in output.rglob("case.json")}
    missing = REQUIRED_CASES[phase] - cases.keys()
    if missing:
        raise ValueError("Missing required evidence cases: " + ", ".join(sorted(missing)))
    profile = "p2p_3app" if phase == "baseline" else "p2p_4app"
    for name, case in cases.items():
        if case["status"] != "passed" or case["profile"] != profile or case["cleanup"] != {"processes_exited": True, "errors": []}:
            raise ValueError(f"Incomplete case or teardown: {name}")
    return {name: "passed" for name in sorted(cases)}


def execute_newman(prefix, output, env, phase, timeout, report):
    folders = [("newman", "P2P baseline 3 app — TC-01 + TC-09")] if phase == "baseline" else [
        ("newman_extp", "EXTP — TC-03 P2P bốn ứng dụng"), ("newman_failp", "FAILP — TC-06 Finance dừng")]
    results = {}
    report["newman"] = dict(status="running", folders=results)
    with tempfile.TemporaryDirectory(prefix="tv1-newman-") as directory:
        cluster = P2PCluster(Path(directory), notification=phase == "extension")
        with cluster:
            for label, folder in folders:
                report["stage"] = label
                if label == "newman_failp":
                    cluster.stop_service("finance")
                command = prefix + ["run", str(ROOT / "postman/p2p.postman_collection.json"), "--folder", folder,
                                    "-e", str(ROOT / f"postman/environments/{cluster.profile}.postman_environment.json"),
                                    "--reporters", "cli,json", "--reporter-json-export", str(output / f"{label}.json"),
                                    "--timeout-request", "10000", "--color", "off"]
                for service in ("academic", "lms", "finance", "notification"):
                    command += ["--env-var", f"{service}_url={cluster.urls[service]}"]
                report.setdefault("commands", []).append(command)
                result = run_command(command, env, timeout)
                (output / f"{label}.txt").write_text(result.stdout + "\n" + result.stderr, encoding="utf-8")
                raw = json.loads((output / f"{label}.json").read_text(encoding="utf-8"))
                if result.returncode or raw["run"]["failures"] or not raw["run"]["stats"]["requests"]["total"]:
                    raise RuntimeError(f"{label} failed; inspect its exported report")
                results[label] = dict(status="passed", stats=raw["run"]["stats"], failures=[])
                if label == "newman_failp":
                    created = next(item for item in raw["run"]["executions"] if item["item"]["name"].endswith("TC-06 create registration"))
                    body = json.loads(bytes(created["response"]["stream"]["data"]))
                    cluster.start_service("finance")
                    restored = cluster.snapshot(event_id=body["event_id"])
                    if restored["finance"] or len(restored["notification"]) != 1 or restored["academic"][0]["integration_status"] != "PARTIAL":
                        raise RuntimeError("Finance restart unexpectedly changed the failed delivery result")
                    results[label]["after_finance_restart"] = restored
        report["newman"] = results["newman"] if phase == "baseline" else dict(status="passed", folders=results)
        report["newman"]["cleanup"] = cluster.cleanup


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--phase", choices=("baseline", "extension"), default="baseline")
    parser.add_argument("--baseline-dir", type=Path, help="Frozen before-baseline directory for extension comparison")
    parser.add_argument("--newman-cli", help="Newman executable/npm shim or newman.js")
    parser.add_argument("--node", default=shutil.which("node"))
    parser.add_argument("--pytest-timeout", type=float, default=180)
    parser.add_argument("--newman-timeout", type=float, default=90)
    args = parser.parse_args(argv)
    now = datetime.now(timezone(timedelta(hours=7)))
    evidence_root = "evidence/baseline_3app/p2p" if args.phase == "baseline" else "evidence/p2p_extension"
    output = (args.output or ROOT / evidence_root / now.strftime("run_%Y%m%d_%H%M%S")).resolve()
    anchor = (args.baseline_dir or ROOT / "evidence/baseline_3app/p2p/20261201_tv1").resolve()
    try:
        if args.pytest_timeout <= 0 or args.newman_timeout <= 0:
            raise ValueError("Command timeouts must be positive")
        prefix = newman_prefix(args.newman_cli or shutil.which("newman"), args.node)
        baseline = validate_baseline(anchor) if args.phase == "extension" else None
        output.mkdir(parents=True, exist_ok=False)
    except (OSError, ValueError, KeyError, BadZipFile) as exc:
        parser.error(str(exc))
    def git(*command):
        try:
            result = subprocess.run(["git", *command], cwd=ROOT, capture_output=True, encoding="utf-8", errors="replace")
        except OSError:
            return None
        return result.stdout.strip() if result.returncode == 0 else None
    report = dict(started_at=now.isoformat(), phase=args.phase, status="running", stage="source_snapshot",
                  scope="TV1 technical evidence; assigned reviewers and shared milestones pending",
                  git_head=git("rev-parse", "HEAD"), working_tree_status=git("status", "--short"),
                  python=sys.version, shared_runner_acceptance=False, newman={"status": "not_run"},
                  harness="tests/p2p_support.py: independent processes, ports and new DB per case")
    exit_code = 0
    try:
        sources = source_files(ROOT)
        hashes = {path.relative_to(ROOT).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest() for path in sources}
        report["source_sha256"] = hashes
        report["packages"] = {name: version(name) for name in ("fastapi", "uvicorn", "pydantic", "httpx", "pytest", "starlette")}
        with ZipFile(output / "source_snapshot.zip", "w", ZIP_DEFLATED) as archive:
            for path in sources:
                archive.write(path, path.relative_to(ROOT).as_posix())
        report["snapshot_sha256"] = hashlib.sha256((output / "source_snapshot.zip").read_bytes()).hexdigest()
        if baseline:
            report["before_baseline"] = dict(path=str(anchor), snapshot_sha256=baseline["snapshot_sha256"],
                                             status="technical baseline frozen; human review pending")
            report["source_changes"] = {name: dict(before=baseline["source_sha256"].get(name), after=hashes.get(name))
                                        for name in sorted(hashes.keys() | baseline["source_sha256"].keys())
                                        if hashes.get(name) != baseline["source_sha256"].get(name)}
            patch = []
            with ZipFile(anchor / "source_snapshot.zip") as archive:
                for name in ("services/academic/app.py", "services/academic/p2p_client.py"):
                    patch += difflib.unified_diff(archive.read(name).decode("utf-8").splitlines(keepends=True),
                                                  (ROOT / name).read_text(encoding="utf-8").splitlines(keepends=True),
                                                  fromfile="before/" + name, tofile="after/" + name)
            (output / "integration_changes.patch").write_text("".join(patch), encoding="utf-8")
        env = dict(os.environ, TV1_EVIDENCE_DIR=str(output), PYTHONIOENCODING="utf-8", PYTHONUTF8="1")
        targets = ["tests/test_e2e_p2p.py"] if args.phase == "baseline" else ["tests/test_e2e_p2p_extension.py", "tests/test_p2p_client.py"]
        command = [sys.executable, "-m", "pytest", *targets, "-q", "--junitxml", str(output / "pytest.xml")]
        report["stage"] = "pytest"
        report["commands"] = [command]
        result = run_command(command, env, args.pytest_timeout)
        (output / "pytest.txt").write_text(result.stdout + "\n" + result.stderr, encoding="utf-8")
        tree = ET.parse(output / "pytest.xml").getroot() if (output / "pytest.xml").exists() else ET.Element("testsuites")
        report["pytest"] = dict(exit_code=result.returncode, tests=len(tree.findall(".//testcase")),
                                 failures=len(tree.findall(".//failure")), errors=len(tree.findall(".//error")), skipped=len(tree.findall(".//skipped")))
        if result.returncode or not report["pytest"]["tests"] or any(report["pytest"][key] for key in ("failures", "errors", "skipped")):
            raise RuntimeError("Pytest did not pass a complete non-skipped run; inspect pytest.txt/xml")
        report["stage"] = "evidence_validation"
        report["case_evidence"] = validate_case_evidence(output, args.phase)
        if prefix:
            execute_newman(prefix, output, env, args.phase, args.newman_timeout, report)
        report["stage"] = "finished"
        report["status"] = "technical_checks_passed_pending_review" if prefix else "pytest_passed_newman_not_run_pending_review"
    except Exception as exc:
        exit_code = 1
        report["status"] = "failed"
        report["error"] = dict(type=type(exc).__name__, message=str(exc))
        if report["stage"].startswith("newman"):
            report["newman"]["status"] = "failed"
        if isinstance(exc, subprocess.TimeoutExpired):
            (output / "command_timeout.txt").write_text(str(exc.output or "") + "\n" + str(exc.stderr or ""), encoding="utf-8")
        (output / "error.txt").write_text(traceback.format_exc(), encoding="utf-8")
    finally:
        if "source_sha256" in report:
            try:
                current = {path.relative_to(ROOT).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest() for path in source_files(ROOT)}
                changed = [name for name in current.keys() | report["source_sha256"].keys() if current.get(name) != report["source_sha256"].get(name)]
                report["source_unchanged_during_run"] = not changed
                if changed:
                    report["status"], exit_code = "failed", 1
                    report["source_changed_during_run"] = sorted(changed)
            except (OSError, ValueError) as exc:
                report["status"], exit_code = "failed", 1
                report["source_unchanged_during_run"] = False
                report["source_verification_error"] = str(exc)
        report["finished_at"] = datetime.now(timezone(timedelta(hours=7))).isoformat()
        (output / "run.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"output": str(output), "status": report["status"], "pytest": report.get("pytest"), "newman": report["newman"]["status"]}, ensure_ascii=False))
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
