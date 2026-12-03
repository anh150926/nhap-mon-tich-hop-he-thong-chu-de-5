"""PACK01: verify manifest, extract a draft and optionally run it in a new venv.

This verifies the supplied artifact only; it never submits it, changes plan
status, or accepts unfinished Hub4/report/team checks.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import stat
import subprocess
import sys
import tempfile
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools.delivery_contract import validate_delivery_evidence

PREFIX = "chu_de_05/"
FORBIDDEN = {".git", ".venv", "venv", "__pycache__", ".pytest_cache", "node_modules", "tmp", "outputs"}


def inspect_archive(path: Path) -> dict:
    """Validate every member before extraction or executing archived source."""
    with ZipFile(path) as archive:
        names = archive.namelist()
        if len(names) != len(set(names)) or len(names) != len({n.casefold() for n in names}):
            raise ValueError("Duplicate or case-colliding archive members")
        for member in archive.infolist():
            name = member.filename
            parts = PurePosixPath(name).parts
            if (not name.startswith(PREFIX) or "\\" in name or ":" in name or ".." in parts
                    or PurePosixPath(name).as_posix() != name or any(part.endswith((".", " ")) for part in parts)):
                raise ValueError(f"Unsafe archive path: {name}")
            if stat.S_ISLNK(member.external_attr >> 16):
                raise ValueError(f"Archive symlink: {name}")
            relative = name[len(PREFIX):]
            rel = PurePosixPath(relative)
            folded = relative.casefold()
            if not rel.parts or any(p.casefold() in FORBIDDEN for p in rel.parts) or ("runtime" in [p.casefold() for p in rel.parts] and folded != "runtime/readme.md"):
                raise ValueError(f"Local runtime/cache member: {name}")
            local_name = rel.name.casefold()
            if local_name == ".env" or local_name.startswith(".env.") and local_name != ".env.example" or rel.suffix.casefold() in {".db", ".sqlite", ".sqlite3", ".pyc", ".log"}:
                raise ValueError(f"Local data member: {name}")
        manifest_name = PREFIX + "PACKAGING_MANIFEST.json"
        if manifest_name not in names:
            raise ValueError("Missing packaging manifest")
        manifest = json.loads(archive.read(manifest_name))
        if not isinstance(manifest, dict) or manifest.get("kind") not in {"draft", "submission_candidate"} or manifest.get("final_acceptance") is not False:
            raise ValueError("Invalid artifact kind/acceptance flag")
        hashes = manifest.get("sha256")
        if not isinstance(hashes, dict) or not hashes or not all(isinstance(name, str) and isinstance(digest, str) for name, digest in hashes.items()):
            raise ValueError("Empty or invalid source manifest")
        expected = {PREFIX + name for name in hashes} | {manifest_name}
        if set(names) != expected:
            raise ValueError("Archive members differ from manifest")
        for name, digest in hashes.items():
            if hashlib.sha256(archive.read(PREFIX + name)).hexdigest() != digest:
                raise ValueError(f"Archive hash mismatch: {name}")
        for required in ["README.md", "requirements.txt", "plan/IMPLEMENTATION_PLAN.csv", "tools/verify_tv1_delivery.py"]:
            if required not in hashes:
                raise ValueError(f"Missing runnable project file: {required}")
        return dict(kind=manifest["kind"], files=len(hashes), blockers=manifest.get("blockers", []),
                    sha256=hashlib.sha256(path.read_bytes()).hexdigest(), final_acceptance=False)


def run_checked(command: list[str], cwd: Path, log: Path, timeout: int) -> None:
    """Keep logs and terminate the owned command tree if it exceeds its budget."""
    options = dict(cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                   text=True, encoding="utf-8", errors="replace",
                   env=dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8"))
    if os.name != "nt":
        options["start_new_session"] = True
    try:
        process = subprocess.Popen(command, **options)
    except OSError as exc:
        log.write_text(f"Command could not start: {type(exc).__name__}: {exc}\n", encoding="utf-8")
        raise
    try:
        output, _ = process.communicate(timeout=timeout)
    except subprocess.TimeoutExpired as exc:
        output = exc.output or ""
        cleanup_error = None
        try:
            if os.name == "nt":
                killed = subprocess.run(["taskkill", "/PID", str(process.pid), "/T", "/F"], capture_output=True, timeout=15)
                if killed.returncode:
                    cleanup_error = f"taskkill exited {killed.returncode}"
            else:
                import signal
                os.killpg(process.pid, signal.SIGKILL)
            output, _ = process.communicate(timeout=15)
        except Exception as cleanup:
            cleanup_error = f"{type(cleanup).__name__}: {cleanup}"
            process.kill()
        finally:
            if isinstance(output, bytes):
                output = output.decode("utf-8", errors="replace")
            note = "\nCommand timed out; process-tree cleanup attempted."
            if cleanup_error:
                note += f" Cleanup error: {cleanup_error}"
            log.write_text(output + note + "\n", encoding="utf-8")
        raise TimeoutError(f"Command timed out; see {log}") from exc
    log.write_text(output, encoding="utf-8")
    if process.returncode:
        raise RuntimeError(f"Command failed ({process.returncode}); see {log}")


def verify(path: Path, output: Path, python: Path, constraints: Path | None = None,
           run_checks: bool = False) -> dict:
    path, output, python = path.resolve(), output.resolve(), python.resolve()
    if output.exists() and any(output.iterdir()):
        raise ValueError("Use a new empty output directory")
    output.mkdir(parents=True, exist_ok=True)
    result = dict(started_at=datetime.now(timezone.utc).isoformat(), status="running",
                  archive=str(path), checks_requested=run_checks, final_acceptance=False,
                  submitted=False, group_m05_accepted=False, hub4_accepted=False, hub_4app_tested=False)
    report_path = output / "verification.json"
    def checkpoint(stage):
        result["stage"] = stage
        report_path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    checkpoint("archive_snapshot")
    try:
        with tempfile.TemporaryDirectory(prefix="tv1-unpacked-") as temporary:
            folder = Path(temporary)
            snapshot = folder / "artifact.zip"
            shutil.copyfile(path, snapshot)
            result["artifact"] = inspect_archive(snapshot)
            checkpoint("extracting")
            with ZipFile(snapshot) as archive:
                archive.extractall(folder)
            project = folder / "chu_de_05"
            manifest = json.loads((project / "PACKAGING_MANIFEST.json").read_text(encoding="utf-8"))
            for name, digest in manifest["sha256"].items():
                if hashlib.sha256((project / name).read_bytes()).hexdigest() != digest:
                    raise ValueError(f"Extracted hash mismatch: {name}")
            result["extraction_hashes_match"] = True
            if run_checks:
                venv = folder / "venv"
                checkpoint("creating_venv")
                run_checked([str(python), "-m", "venv", str(venv)], project, output / "venv.txt", 120)
                executable = venv / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
                command = [str(executable), "-m", "pip", "install", "-r", str(project / "requirements.txt")]
                if constraints:
                    frozen = output / "verification_constraints.txt"
                    frozen.write_bytes(constraints.resolve().read_bytes())
                    command.extend(["-c", str(frozen)])
                checkpoint("installing_dependencies")
                run_checked(command, project, output / "pip_install.txt", 360)
                run_checked([str(executable), "-m", "pip", "check"], project, output / "pip_check.txt", 60)
                with (output / "packages.json").open("w", encoding="utf-8") as packages:
                    subprocess.run([str(executable), "-m", "pip", "list", "--format=json"], cwd=project,
                                   stdout=packages, check=True, timeout=60)
                run_checked([str(executable), "scripts/check_structure.py"], project, output / "structure.txt", 60)
                destination = output / "delivery"
                checkpoint("running_delivery_checks")
                run_checked([str(executable), "tools/verify_tv1_delivery.py", "--output", str(destination)],
                            project, output / "delivery.txt", 600)
                checkpoint("reconciling_evidence")
                validated = validate_delivery_evidence(project, destination)
                result.update(fresh_venv=True, independent_evidence_validation=True, **validated)
            if hashlib.sha256(path.read_bytes()).hexdigest() != result["artifact"]["sha256"]:
                raise ValueError("Input archive changed during verification")
        result["status"] = "unpacked_checks_passed" if run_checks else "archive_verified_checks_not_run"
    except Exception as exc:
        result.update(status="failed", error={"type": type(exc).__name__, "message": str(exc)})
        raise
    finally:
        result["finished_at"] = datetime.now(timezone.utc).isoformat()
        report_path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return result


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--python", type=Path, default=Path(sys.executable))
    parser.add_argument("--constraints", type=Path)
    parser.add_argument("--run-checks", action="store_true")
    args = parser.parse_args()
    try:
        result = verify(args.archive, args.output, args.python, args.constraints, args.run_checks)
    except Exception as exc:
        print(str(exc), file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
