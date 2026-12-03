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
            reader = csv.DictReader(stream)
            required = {"Mã việc", "Trạng thái", "Chờ để bắt đầu", "Chờ để nghiệm thu"}
            if not required.issubset(reader.fieldnames or []):
                missing.append("Kế hoạch thiếu cột trạng thái/phụ thuộc")
                rows = {}
            else:
                source = list(reader)
                if any(None in row or any(row.get(key) is None for key in required) for row in source):
                    missing.append("Kế hoạch có dòng thiếu/thừa ô; cần sửa CSV trước khi tạo gói cuối")
                rows = {row["Mã việc"]: row for row in source}
                if len(rows) != len(source):
                    missing.append("Kế hoạch có mã việc trùng")
        visited, active = set(), set()

        def visit(task):
            if task in active:
                missing.append(f"Phụ thuộc vòng tại {task}")
                return
            if task in visited:
                return
            visited.add(task)
            active.add(task)
            row = rows.get(task)
            if row is None:
                missing.append(f"Thiếu đầu vào {task} trong kế hoạch")
            else:
                if row["Trạng thái"] != "Hoàn thành":
                    missing.append(f"{task} chưa được xác nhận Hoàn thành trong kế hoạch")
                for key in ("Chờ để bắt đầu", "Chờ để nghiệm thu"):
                    for dependency in (row[key] or "").split(","):
                        dependency = dependency.strip()
                        if dependency and dependency != "—":
                            visit(dependency)
            active.remove(task)

        for task in ("FINAL01", "M05"):
            visit(task)
    else:
        missing.append("Thiếu kế hoạch nghiệm thu")
    pdf = root / "report/BAO_CAO_CHU_DE_5.pdf"
    if not pdf.is_file():
        missing.append("Thiếu báo cáo PDF cuối")
    else:
        content = pdf.read_bytes()
        if not content.startswith(b"%PDF-") or not content.rstrip().endswith(b"%%EOF"):
            missing.append("Báo cáo PDF không có header/kết thúc PDF hợp lệ; cần xuất và review bản thật")
    return missing


def package(root: Path, output: Path, draft: bool = False) -> dict:
    root, output = root.resolve(), output.resolve()
    if output.exists():
        raise FileExistsError(f"Refusing to overwrite existing package: {output}")
    blockers = final_blockers(root)
    if blockers and not draft:
        raise ValueError("Chưa đủ điều kiện đóng gói cuối: " + "; ".join(blockers) + ". Dùng --draft để chuẩn bị bản nháp.")
    if output.is_relative_to(root):
        raise ValueError("Đặt ZIP ngoài thư mục source để tránh đóng gói lồng các bản nộp")
    candidates = [root / name for name in ("README.md", "requirements.txt", ".env.example", ".gitignore", "runtime/README.md")]
    candidates += [path for folder in FOLDERS for path in (root / folder).rglob("*") if path.is_file()]
    files = []
    for path in sorted(set(candidates)):
        if not path.is_file():
            continue
        relative = path.relative_to(root)
        folded = relative.as_posix().casefold()
        local_name = path.name.casefold()
        if (any(part.casefold() in EXCLUDED for part in relative.parts) and folded != "runtime/readme.md") or local_name == ".env" or local_name.startswith(".env.") and local_name != ".env.example":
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
    parser.add_argument("--output", type=Path)
    parser.add_argument("--check-only", action="store_true", help="Read final-package prerequisites without creating a ZIP")
    args = parser.parse_args()
    if args.check_only:
        blockers = final_blockers(ROOT)
        print(json.dumps(dict(package_prerequisites_ready=not blockers, blockers=blockers, final_acceptance=False), ensure_ascii=False))
        return
    if args.output is None:
        parser.error("--output is required unless --check-only is used")
    try:
        result = package(ROOT, args.output, args.draft)
    except (OSError, ValueError) as exc:
        raise SystemExit(str(exc)) from exc
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
