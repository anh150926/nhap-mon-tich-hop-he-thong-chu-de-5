"""Start/stop an isolated demo profile and wait for service health."""
from __future__ import annotations

import argparse
import json
import math
import os
import signal
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROFILES = {"p2p_3app": ("P2P", False), "hub_3app": ("HUB", False),
            "p2p_4app": ("P2P", True), "hub_4app": ("HUB", True)}
SERVICES = {"hub": ("hub.app:app", False), "academic": ("services.academic.app:app", False),
            "lms": ("services.lms.app:app", False), "finance": ("services.finance.app:create_app", True),
            "notification": ("services.notification.app:app", False)}


def service_names(profile: str) -> list[str]:
    arch, notification = PROFILES[profile]
    return (["hub"] if arch == "HUB" else []) + ["academic", "lms", "finance"] + (["notification"] if notification else [])


def runtime_path(profile: str, override: str | None) -> Path:
    path = Path(override).resolve() if override else (ROOT / "runtime" / profile).resolve()
    if override is None and path.parent != (ROOT / "runtime").resolve():
        raise RuntimeError("Invalid profile runtime path")
    if override is not None:
        temp_root = Path(tempfile.gettempdir()).resolve()
        if path.name != profile or path.parent.name != "runtime" or temp_root not in path.parents:
            raise RuntimeError("Custom runtime must be <system-temp>/<case>/runtime/<profile>")
    return path


def healthy(port: int) -> bool:
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=0.5) as response:
            return response.status == 200
    except (OSError, urllib.error.URLError):
        return False


def pid_alive(pid: int) -> bool:
    if os.name == "nt":
        result = subprocess.run(
            ["tasklist", "/FI", f"PID eq {pid}", "/FO", "CSV", "/NH"],
            capture_output=True, text=True, timeout=5,
        )
        if result.returncode:
            raise RuntimeError(f"Cannot inspect PID {pid}: {result.stderr}")
        import csv
        return any(len(row) > 1 and row[1] == str(pid) for row in csv.reader(result.stdout.splitlines()))
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False


def stop_record(record: dict) -> None:
    errors = []
    for item in reversed(record.get("processes", [])):
        pid = int(item["pid"])
        try:
            if not pid_alive(pid):
                continue
            if os.name == "nt":
                result = subprocess.run(["taskkill", "/PID", str(pid), "/T"], capture_output=True, timeout=10)
                if result.returncode:
                    result = subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True, timeout=10)
                if result.returncode and pid_alive(pid):
                    errors.append(f"taskkill PID {pid}: {result.stderr.decode(errors='replace')}")
            else:
                os.killpg(pid, signal.SIGTERM)
        except ProcessLookupError:
            pass
        except (OSError, subprocess.TimeoutExpired) as exc:
            errors.append(f"PID {pid}: {exc}")
    for item in record.get("processes", []):
        pid = int(item["pid"])
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline:
            if not pid_alive(pid):
                break
            time.sleep(0.2)
        else:
            if os.name != "nt":
                try:
                    os.killpg(pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                kill_deadline = time.monotonic() + 5
                while time.monotonic() < kill_deadline:
                    try:
                        os.kill(pid, 0)
                    except ProcessLookupError:
                        break
                    time.sleep(0.2)
                else:
                    errors.append(f"PID {pid} did not exit after SIGKILL")
            else:
                errors.append(f"PID {pid} did not exit before timeout")
    if errors:
        raise RuntimeError("Could not confirm runner process shutdown: " + "; ".join(errors))


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("start", "stop", "status"))
    parser.add_argument("--profile", choices=PROFILES, default="p2p_3app")
    parser.add_argument("--base-port", type=int, default=8000)
    parser.add_argument("--runtime-dir")
    parser.add_argument("--timeout", type=float, default=30)
    args = parser.parse_args()
    runtime = runtime_path(args.profile, args.runtime_dir)
    meta = runtime / "run_cluster.json"
    names = service_names(args.profile)
    if args.action == "status":
        print(json.dumps({name: healthy(args.base_port + list(SERVICES).index(name)) for name in names}))
        return 0
    if args.action == "stop":
        if not meta.exists():
            print("No runner record for this runtime.")
            return 0
        stop_record(json.loads(meta.read_text(encoding="utf-8")))
        meta.unlink()
        print(f"Stopped {args.profile}.")
        return 0
    if not 1024 <= args.base_port <= 65531:
        parser.error("base-port must be 1024..65531")
    if not math.isfinite(args.timeout) or args.timeout <= 0:
        parser.error("timeout must be finite and positive")
    if args.profile == "hub_4app":
        raise SystemExit("hub_4app requires the EXTH Notification route; baseline Hub is still 3-app.")
    if meta.exists():
        raise SystemExit(f"Runner record exists at {meta}; stop this runtime first.")
    ports = [args.base_port + list(SERVICES).index(name) for name in names]
    for port in ports:
        with socket.socket() as sock:
            try:
                sock.bind(("127.0.0.1", port))
            except OSError:
                raise SystemExit(f"Port {port} is busy; no processes started.")
    runtime.mkdir(parents=True, exist_ok=True)
    arch, notification = PROFILES[args.profile]
    env = os.environ.copy()
    env.update(ARCH=arch, ENABLE_NOTIFICATION="1" if notification else "0", DEMO_PROFILE=args.profile,
               PYTHONIOENCODING="utf-8", PYTHONUTF8="1",
               DEMO_DATA_DIR=str(runtime), RUNTIME_DIR=str(runtime),
               SEED_FILE=str(ROOT / "data" / "seed_data.json"),
               ACADEMIC_DB_PATH=str(runtime / "academic.db"), LMS_DB_PATH=str(runtime / "lms.db"),
               FINANCE_DB_PATH=str(runtime / "finance.db"), HUB_LOG_DB_PATH=str(runtime / "hub_logs.db"),
               NOTIFICATION_DB_PATH=str(runtime / "notification.db"))
    for name in SERVICES:
        port = args.base_port + list(SERVICES).index(name)
        env[f"{name.upper()}_URL"] = env[f"{name.upper()}_BASE_URL"] = f"http://127.0.0.1:{port}"
    record = {"profile": args.profile, "base_port": args.base_port, "runtime": str(runtime), "processes": []}
    try:
        for name in names:
            port = args.base_port + list(SERVICES).index(name)
            with socket.socket() as sock:
                sock.bind(("127.0.0.1", port))
            module, factory = SERVICES[name]
            cmd = [sys.executable, "-m", "uvicorn", module] + (["--factory"] if factory else []) + ["--host", "127.0.0.1", "--port", str(port)]
            with (runtime / f"{name}.log").open("ab") as log:
                kwargs = {"cwd": ROOT, "env": env, "stdout": log, "stderr": subprocess.STDOUT}
                if os.name == "nt":
                    kwargs["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.CREATE_NO_WINDOW
                else:
                    kwargs["start_new_session"] = True
                proc = subprocess.Popen(cmd, **kwargs)
            record["processes"].append({"name": name, "pid": proc.pid, "port": port})
            meta.write_text(json.dumps(record, indent=2), encoding="utf-8")
            deadline = time.monotonic() + args.timeout
            while time.monotonic() < deadline and proc.poll() is None and not healthy(port):
                time.sleep(0.2)
            if proc.poll() is not None or not healthy(port):
                raise RuntimeError(f"{name} health timeout; inspect {runtime / (name + '.log')}")
            print(f"{name}: healthy on {port}")
    except Exception as exc:
        try:
            stop_record(record)
        except Exception as cleanup_exc:
            raise SystemExit(f"{exc}; cleanup failed; record preserved at {meta}: {cleanup_exc}")
        meta.unlink(missing_ok=True)
        raise SystemExit(str(exc))
    print(f"Started {args.profile} at {runtime}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
