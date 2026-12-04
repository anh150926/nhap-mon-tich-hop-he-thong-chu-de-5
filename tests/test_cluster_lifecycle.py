"""Runner regressions for PID matching, cleanup failure, and reset boundaries."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]


def module(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


@pytest.mark.skipif(sys.platform != "win32", reason="Windows tasklist protocol")
@pytest.mark.parametrize("reported_pid,expected", [(3124, False), (124, True)])
def test_tasklist_matches_exact_pid(monkeypatch, reported_pid, expected):
    runner = module("run_cluster")
    monkeypatch.setattr(runner.subprocess, "run", lambda *a, **k: SimpleNamespace(
        returncode=0, stdout=f'"python.exe","{reported_pid}","Console","1","1,000 K"\n', stderr=""))
    assert runner.pid_alive(124) is expected


def test_stop_keeps_record_when_shutdown_cannot_be_confirmed(tmp_path, monkeypatch):
    runner = module("run_cluster")
    runtime = tmp_path / "runtime" / "p2p_3app"
    runtime.mkdir(parents=True)
    record = runtime / "run_cluster.json"
    content = json.dumps({"processes": [{"pid": 123}]})
    record.write_text(content, encoding="utf-8")
    monkeypatch.setattr(runner, "runtime_path", lambda *a: runtime)
    monkeypatch.setattr(sys, "argv", ["run_cluster.py", "stop"])
    def fail(_):
        raise RuntimeError("shutdown unconfirmed")
    monkeypatch.setattr(runner, "stop_record", fail)
    with pytest.raises(RuntimeError, match="shutdown unconfirmed"):
        runner.main()
    assert record.read_text(encoding="utf-8") == content


def test_reset_refuses_running_profile_and_path_outside_temp(tmp_path, monkeypatch):
    reset = module("reset_demo")
    runtime = tmp_path / "runtime" / "p2p_3app"
    runtime.mkdir(parents=True)
    (runtime / "run_cluster.json").write_text("{}", encoding="utf-8")
    monkeypatch.setattr(sys, "argv", ["reset_demo.py", "--runtime-dir", str(runtime), "--yes"])
    with pytest.raises(SystemExit, match="stop this profile"):
        reset.main()
    outside = ROOT / "data"
    monkeypatch.setattr(sys, "argv", ["reset_demo.py", "--runtime-dir", str(outside), "--yes"])
    with pytest.raises(SystemExit, match="Custom runtime"):
        reset.main()


def test_busy_port_does_not_start_or_record_processes(tmp_path, monkeypatch):
    import socket
    runner = module("run_cluster")
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        listener.listen()
        base = listener.getsockname()[1] - 1
        monkeypatch.setattr(runner, "runtime_path", lambda *a: tmp_path)
        monkeypatch.setattr(sys, "argv", ["run_cluster.py", "start", "--base-port", str(base)])
        with pytest.raises(SystemExit, match="busy"):
            runner.main()
    assert not (tmp_path / "run_cluster.json").exists()
