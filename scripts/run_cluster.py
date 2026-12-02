"""TV3 RUN01: start, inspect, and stop only processes owned by this runner."""
from __future__ import annotations
import argparse, json, os, signal, socket, subprocess, sys, time, urllib.error, urllib.request
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
PROFILES={"p2p_3app":("P2P",False),"hub_3app":("HUB",False),"p2p_4app":("P2P",True),"hub_4app":("HUB",True)}
SERVICES={"hub":(8000,"hub.app:app",False),"academic":(8001,"services.academic.app:app",False),"lms":(8002,"services.lms.app:app",False),"finance":(8003,"services.finance.app:create_app",True),"notification":(8004,"services.notification.app:app",False)}

def paths(profile):
    runtime=(ROOT/"runtime"/profile).resolve()
    if runtime.parent != (ROOT/"runtime").resolve(): raise RuntimeError("Invalid profile runtime path")
    return runtime, runtime/"run_cluster.json"

def selected(profile, arch, notification):
    names=["academic","lms","finance"]
    if arch=="HUB": names.insert(0,"hub")
    if notification: names.append("notification")
    return names

def port_free(port):
    with socket.socket() as s:
        try: s.bind(("127.0.0.1",port)); return True
        except OSError: return False

def health(name, port):
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/health",timeout=0.5) as r:
            return r.status==200
    except (OSError, urllib.error.URLError): return False

def stop_record(record, force=False):
    errors=[]
    for item in reversed(record.get("processes",[])):
        pid=int(item["pid"])
        try:
            if os.name=="nt":
                result=subprocess.run(["taskkill","/PID",str(pid),"/T",*( ["/F"] if force else [])],check=False,capture_output=True,timeout=10)
                if result.returncode not in (0,128) and not force:
                    # Windows may refuse graceful termination of a process tree;
                    # escalate only for the runner-owned PID recorded in metadata.
                    result=subprocess.run(["taskkill","/PID",str(pid),"/T","/F"],check=False,capture_output=True,timeout=10)
                if result.returncode not in (0,128): errors.append(f"taskkill PID {pid} failed: {result.stderr.decode(errors='replace')}")
            else:
                os.killpg(pid, signal.SIGKILL if force else signal.SIGTERM)
        except ProcessLookupError: pass
        except (PermissionError, OSError, subprocess.TimeoutExpired) as exc: errors.append(f"PID {pid}: {exc}")
    deadline=time.monotonic()+10
    for item in record.get("processes",[]):
        pid=int(item["pid"])
        while time.monotonic()<deadline:
            if os.name=="nt":
                result=subprocess.run(["tasklist","/FI",f"PID eq {pid}","/NH"],capture_output=True,text=True,timeout=3)
                alive=result.returncode==0 and str(pid) in result.stdout
            else:
                try: os.kill(pid,0); alive=True
                except ProcessLookupError: alive=False
                except PermissionError: alive=True
            if not alive: break
            time.sleep(.2)
        else: errors.append(f"PID {pid} did not exit before timeout")
    if errors: raise RuntimeError("Could not confirm all runner processes stopped: " + "; ".join(errors))

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("action",choices=("start","stop","status")); p.add_argument("--profile",choices=PROFILES,default="p2p_3app"); p.add_argument("--base-port",type=int,default=8000); p.add_argument("--timeout",type=float,default=30); a=p.parse_args()
    for stream in (sys.stdout,sys.stderr):
        if hasattr(stream,"reconfigure"): stream.reconfigure(encoding="utf-8",errors="replace")
    arch,notif=PROFILES[a.profile]; runtime,meta=paths(a.profile); names=selected(a.profile,arch,notif)
    if a.action=="status":
        print(json.dumps({n:health(n,SERVICES[n][0]+a.base_port-8000) for n in names},ensure_ascii=False)); return
    if a.action=="stop":
        if not meta.exists(): print("No runner process record for this profile."); return
        record=json.loads(meta.read_text(encoding="utf-8")); stop_record(record); meta.unlink(missing_ok=True); print(f"Stopped runner-owned services for {a.profile}."); return
    if notif:
        # Notification is not integrated into the baseline dispatch paths yet.
        raise SystemExit("4app profile is not ready: Notification route/adapter must be added after the 3app baseline.")
    if not 1024 <= a.base_port <= 65531: raise SystemExit("base-port must be between 1024 and 65531")
    runtime.mkdir(parents=True,exist_ok=True)
    if meta.exists(): raise SystemExit(f"Runner record exists ({meta}); run stop/status first.")
    ports=[a.base_port+SERVICES[n][0]-8000 for n in names]
    busy=[port for port in ports if not port_free(port)]
    if busy: raise SystemExit(f"Port(s) already in use: {busy}; no processes were started.")
    env=os.environ.copy(); env.update(ARCH=arch,ENABLE_NOTIFICATION="0",DEMO_PROFILE=a.profile,DEMO_DATA_DIR=str(runtime),RUNTIME_DIR=str(runtime),SEED_FILE=str(ROOT/"data"/"seed_data.json"),ACADEMIC_DB_PATH=str(runtime/"academic.db"),LMS_DB_PATH=str(runtime/"lms.db"),FINANCE_DB_PATH=str(runtime/"finance.db"),NOTIFICATION_DB_PATH=str(runtime/"notification.db"),HUB_LOG_DB_PATH=str(runtime/"hub_logs.db"))
    offsets={"hub":0,"academic":1,"lms":2,"finance":3,"notification":4}
    for name,off in offsets.items():
        url=f"http://127.0.0.1:{a.base_port+off}"; env[f"{name.upper()}_URL"]=url; env[f"{name.upper()}_BASE_URL"]=url
    env["ACADEMIC_PORT"]=str(a.base_port+1); env["FINANCE_PORT"]=str(a.base_port+3)
    record={"profile":a.profile,"base_port":a.base_port,"processes":[]}
    try:
        for name in names:
            port=a.base_port+offsets[name]
            if not port_free(port): raise RuntimeError(f"Port {port} became busy before starting {name}")
            module=SERVICES[name][1]; cmd=[sys.executable,"-m","uvicorn",module,"--factory"] if SERVICES[name][2] else [sys.executable,"-m","uvicorn",module]
            cmd += ["--host","127.0.0.1","--port",str(port)]
            log=open(runtime/f"{name}.log","ab")
            kwargs={"cwd":ROOT,"env":env,"stdout":log,"stderr":subprocess.STDOUT}
            if os.name=="nt": kwargs["creationflags"]=subprocess.CREATE_NEW_PROCESS_GROUP
            else: kwargs["start_new_session"]=True
            proc=subprocess.Popen(cmd,**kwargs); record["processes"].append({"name":name,"pid":proc.pid,"port":port}); meta.write_text(json.dumps(record,indent=2),encoding="utf-8")
            deadline=time.time()+a.timeout
            while time.time()<deadline and proc.poll() is None and not health(name,port): time.sleep(.25)
            if proc.poll() is not None or not health(name,port): raise RuntimeError(f"{name} did not become healthy; inspect {runtime/name}.log")
            print(f"{name}: healthy on {port}")
    except Exception as exc:
        try: stop_record(record,force=True)
        except Exception as stop_exc: raise SystemExit(f"{exc}; cleanup failed and runner record was preserved at {meta}: {stop_exc}")
        meta.unlink(missing_ok=True); raise SystemExit(str(exc))
    print(f"Profile {a.profile} started. Logs/runtime: {runtime}")
if __name__=="__main__": main()
