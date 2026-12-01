"""TV3 E2E00 helpers. No server starts or DB resets during pytest collection."""
from __future__ import annotations
import os, subprocess, sys
from pathlib import Path
import pytest
ROOT=Path(__file__).resolve().parents[1]
@pytest.fixture
def demo_profile(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    """Isolated profile env for service/API tests; callers opt into starting servers."""
    runtime=tmp_path/"runtime"; runtime.mkdir()
    values={"DEMO_DATA_DIR":str(runtime),"RUNTIME_DIR":str(runtime),"SEED_FILE":str(ROOT/"data"/"seed_data.json"),"ACADEMIC_DB_PATH":str(runtime/"academic.db"),"LMS_DB_PATH":str(runtime/"lms.db"),"FINANCE_DB_PATH":str(runtime/"finance.db"),"NOTIFICATION_DB_PATH":str(runtime/"notification.db"),"HUB_LOG_DB_PATH":str(runtime/"hub_logs.db")}
    for key,value in values.items(): monkeypatch.setenv(key,value)
    return runtime

@pytest.fixture
def run_demo_cluster():
    """Factory to start/stop a chosen RUN01 profile explicitly within a test."""
    started=[]
    def manage(action: str, profile: str="p2p_3app", timeout: float=30):
        result=subprocess.run([sys.executable,str(ROOT/"scripts"/"run_cluster.py"),action,"--profile",profile,"--timeout",str(timeout)],cwd=ROOT,text=True,capture_output=True)
        if result.returncode: raise RuntimeError(result.stdout+result.stderr)
        if action=="start": started.append(profile)
        if action=="stop" and profile in started: started.remove(profile)
        return result.stdout
    yield manage
    for profile in reversed(started):
        subprocess.run([sys.executable,str(ROOT/"scripts"/"run_cluster.py"),"stop","--profile",profile],cwd=ROOT,capture_output=True)
