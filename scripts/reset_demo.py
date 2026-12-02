"""TV3 RUN01: remove only this profile's known SQLite files, while stopped."""
from __future__ import annotations
import argparse, sqlite3
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
PROFILES=("p2p_3app","hub_3app","p2p_4app","hub_4app")
DBS=("academic.db","lms.db","finance.db","notification.db","hub_logs.db")
def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("--profile",choices=PROFILES,default="p2p_3app"); p.add_argument("--yes",action="store_true",help="confirm reset of the selected profile databases"); a=p.parse_args()
    runtime=(ROOT/"runtime"/a.profile).resolve()
    if runtime.parent != (ROOT/"runtime").resolve(): raise SystemExit("Refusing path outside runtime profile directory")
    meta=runtime/"run_cluster.json"
    if meta.exists(): raise SystemExit("Runner process record exists. Stop that profile before reset.")
    files=[runtime/name for name in DBS if (runtime/name).is_file()]
    if not files: print(f"No demo databases found for {a.profile}."); return
    if not a.yes:
        print("Would reset only these profile DBs:"); [print(f"  {f}") for f in files]; print("Re-run with --yes to confirm."); return
    for f in files:
        # Validate SQLite before unlinking; reject non-SQLite files with matching names.
        conn=None
        try:
            conn=sqlite3.connect(f, timeout=2)
            conn.execute("PRAGMA schema_version").fetchone()
        except sqlite3.Error as exc: raise SystemExit(f"Refusing non-SQLite file {f}: {exc}")
        finally:
            if conn is not None: conn.close()
    for f in files:
        try: f.unlink()
        except PermissionError as exc:
            raise SystemExit(f"Cannot reset {f}; a process may still have it open (Windows WinError 32). Stop the profile and close SQLite users, then retry. Details: {exc}")
    print(f"Reset {len(files)} database(s) for {a.profile}.")
if __name__=="__main__": main()
