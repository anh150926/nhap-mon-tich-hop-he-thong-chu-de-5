"""Run real-service smoke scenarios one profile at a time and preserve evidence."""
from __future__ import annotations

import argparse
from datetime import datetime
import os
from pathlib import Path
import signal
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def run_profile(profile: str, evidence: Path, timeout: float) -> int:
    evidence.mkdir(parents=True, exist_ok=True)
    command = [sys.executable, "-m", "pytest", "-q", str(ROOT / "tests" / "test_e2e_smoke.py"),
               "--demo-profile", profile, "--evidence-dir", str(evidence)]
    kwargs = {"cwd": ROOT, "stdout": subprocess.PIPE, "stderr": subprocess.STDOUT,
              "text": True, "encoding": "utf-8",
              "env": dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1")}
    if os.name != "nt":
        kwargs["start_new_session"] = True
    process = subprocess.Popen(command, **kwargs)
    try:
        output, _ = process.communicate(timeout=timeout)
        code = process.returncode
    except subprocess.TimeoutExpired:
        if os.name == "nt":
            subprocess.run(["taskkill", "/PID", str(process.pid), "/T", "/F"], capture_output=True, timeout=10)
        else:
            os.killpg(process.pid, signal.SIGKILL)
        output, _ = process.communicate(timeout=10)
        output += f"\nScenario exceeded timeout of {timeout} seconds; process tree stopped.\n"
        code = 124
    (evidence / "pytest.txt").write_text(output, encoding="utf-8")
    print(f"[{profile}]\n{output}", end="")
    return code


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", choices=("p2p_3app", "hub_3app", "p2p_4app", "hub_4app", "both"), default="both")
    parser.add_argument("--output", type=Path, default=None, help="evidence output directory")
    parser.add_argument("--timeout", type=float, default=180, help="maximum seconds per profile")
    args = parser.parse_args()
    if args.timeout <= 0:
        parser.error("timeout must be positive")
    output = args.output or (ROOT / "evidence" / f"e2e00_smoke_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
    output = output.resolve()
    profiles = ("p2p_3app", "hub_3app") if args.profile == "both" else (args.profile,)
    failures = []
    for profile in profiles:
        code = run_profile(profile, output / profile, args.timeout)
        if code:
            failures.append((profile, code))
    print(f"Evidence: {output}")
    if failures:
        print("Failed profiles: " + ", ".join(f"{profile} (exit {code})" for profile, code in failures))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())