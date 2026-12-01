"""TV1/PACK01 preparation: produce an explicit draft or gate the final package."""
import argparse
import csv
from datetime import datetime, timezone, timedelta
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
FOLDERS = ("common", "data", "docs", "evidence", "hub", "plan", "postman", "report", "services", "scripts", "tests", "tools")
EXCLUDED = {".git", ".venv", "venv", "__pycache__", ".pytest_cache", "node_modules", "runtime", "tmp", "outputs", "dist"}
EXTENSIONS = {".py", ".json", ".md", ".txt", ".csv", ".xlsx", ".pdf", ".docx", ".png", ".svg", ".mmd", ".ps1", ".zip", ".xml", ".patch"}


def final_blockers(root: Path) -> list[str]:
    missing = []
    plan = root / "plan/IMPLEMENTATION_PLAN.csv"
    if plan.exists():
        with plan.open(encoding="utf-8-sig", newline="") as stream:
            rows = {row["Mã việc"]: row for row in csv.DictReader(stream)}
        for task in ("FINAL01", "M05"):
            if rows.get(task, {}).get("Trạng thái") != "Hoàn thành":
                missing.append(f"{task} chưa được xác nhận Hoàn thành trong kế hoạch")
    else:
        missing.append("Thiếu kế hoạch nghiệm thu")
    if not (root / "report/BAO_CAO_CHU_DE_5.pdf").is_file():
        missing.append("Thiếu báo cáo PDF cuối")
    return missing


def package(root: Path, output: Path, draft: bool = False) -> dict:
    root, output = root.resolve(), output.resolve()
    if output.exists():
        raise FileExistsError(f"Refusing to overwrite existing package: {output}")
    blockers = final_blockers(root)
    if blockers and not draft:
        raise ValueError("Chưa đủ điều kiện đóng gói cuối: " + "; ".join(blockers) + ". Dùng --draft để chuẩn bị bản nháp.")
    candidates = [root / name for name in ("README.md", "requirements.txt", ".env.example", ".gitignore")]
    candidates += [path for folder in FOLDERS for path in (root / folder).rglob("*") if path.is_file()]
    files = []
    for path in sorted(set(candidates)):
        if not path.is_file():
            continue
        relative = path.relative_to(root)
        if any(part in EXCLUDED for part in relative.parts) or path.name == ".env" or path.name.startswith(".env.") and path.name != ".env.example":
            continue
        if path.suffix.lower() not in EXTENSIONS and path.name not in (".env.example", ".gitignore"):
            continue
        if not path.resolve().is_relative_to(root):
            raise ValueError(f"Source path leaves project: {relative}")
        files.append((path, relative.as_posix()))
    manifest = dict(kind="draft" if draft else "submission_candidate", final_acceptance=False,
                    note="Bản nháp chuẩn bị; không phải xác nhận nghiệm thu/nộp." if draft else "Cần chạy lại bản giải nén và nhóm xác nhận trước nộp.",
                    created_at=datetime.now(timezone(timedelta(hours=7))).isoformat(), blockers=blockers,
                    sha256={name: hashlib.sha256(path.read_bytes()).hexdigest() for path, name in files})
    output.parent.mkdir(parents=True, exist_ok=True)
    fd, staging_name = tempfile.mkstemp(prefix=".pack-", suffix=".zip", dir=output.parent)
    os.close(fd)
    staging = Path(staging_name)
    try:
        with ZipFile(staging, "w", ZIP_DEFLATED) as archive:
            for path, relative in files:
                archive.write(path, "chu_de_05/" + relative)
            archive.writestr("chu_de_05/PACKAGING_MANIFEST.json", json.dumps(manifest, ensure_ascii=False, indent=2))
        # Verify before publishing; never leave a corrupt/partial ZIP at the requested path.
        with ZipFile(staging) as archive:
            if archive.testzip() is not None:
                raise ValueError("Archive integrity check failed")
            for relative, digest in manifest["sha256"].items():
                if hashlib.sha256(archive.read("chu_de_05/" + relative)).hexdigest() != digest:
                    raise ValueError(f"Source changed while packaging: {relative}")
        os.link(staging, output)  # Same-volume atomic publication; refuses an existing target.
    finally:
        staging.unlink(missing_ok=True)
    return dict(path=str(output), kind=manifest["kind"], files=len(files), blockers=blockers,
                sha256=hashlib.sha256(output.read_bytes()).hexdigest(), final_acceptance=False)


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="backslashreplace")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--draft", action="store_true")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        result = package(ROOT, args.output, args.draft)
    except (OSError, ValueError) as exc:
        raise SystemExit(str(exc)) from exc
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
