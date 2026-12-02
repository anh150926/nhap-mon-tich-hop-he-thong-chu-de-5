"""Reset only known SQLite files inside one stopped profile runtime."""
import argparse
import sqlite3
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROFILES = ("p2p_3app", "hub_3app", "p2p_4app", "hub_4app")
DATABASES = ("academic.db", "lms.db", "finance.db", "notification.db", "hub_logs.db")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", choices=PROFILES, default="p2p_3app")
    parser.add_argument("--runtime-dir")
    parser.add_argument("--yes", action="store_true", help="confirm deletion of listed demo databases")
    args = parser.parse_args()
    runtime = Path(args.runtime_dir).resolve() if args.runtime_dir else (ROOT / "runtime" / args.profile).resolve()
    if not args.runtime_dir and runtime.parent != (ROOT / "runtime").resolve():
        raise SystemExit("Refusing runtime path outside runtime/profile")
    if args.runtime_dir:
        temp_root = Path(tempfile.gettempdir()).resolve()
        if runtime.name != args.profile or runtime.parent.name != "runtime" or temp_root not in runtime.parents:
            raise SystemExit("Custom runtime must be <system-temp>/<case>/runtime/<profile>")
    if (runtime / "run_cluster.json").exists():
        raise SystemExit("Runner record exists; stop this profile before reset")
    files = [runtime / name for name in DATABASES if (runtime / name).is_file()]
    if not files:
        print(f"No demo databases found in {runtime}")
        return 0
    for path in files:
        conn = None
        try:
            conn = sqlite3.connect(str(path), timeout=2)
            conn.execute("PRAGMA schema_version").fetchone()
        except sqlite3.Error as exc:
            raise SystemExit(f"Refusing non-SQLite file {path}: {exc}")
        finally:
            if conn is not None:
                conn.close()
    if not args.yes:
        print("Would reset only these database files:")
        for path in files:
            print(f"  {path}")
        print("Pass --yes to confirm.")
        return 0
    for path in files:
        try:
            path.unlink()
        except PermissionError as exc:
            raise SystemExit(f"Cannot delete {path}; a process still holds it (Windows WinError 32): {exc}")
    print(f"Reset {len(files)} database(s) in {runtime}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
