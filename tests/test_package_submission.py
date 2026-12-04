"""PACK01 preparation checks: exclude local secrets/runtime and prevent false final output."""
import json
import csv
from zipfile import ZipFile

import pytest

from tools.package_submission import final_blockers, package


def test_draft_excludes_local_data_and_manifest_matches(tmp_path):
    root = tmp_path / "project"
    for name, body in {"README.md": "readme", "requirements.txt": "pytest", ".env.example": "DEMO=1",
                       ".env": "SECRET=value", "services/academic/app.py": "pass", "services/.env.local": "SECRET=value",
                       "services/academic.db": "private db", "services/__pycache__/cached.py": "cached",
                       "runtime/test/academic.db": "runtime", "evidence/TC-01/logs.txt": "fake data log",
                       "evidence/extension/integration_changes.patch": "--- before\n+++ after\n"}.items():
        target = root / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(body, encoding="utf-8")
    result = package(root, tmp_path / "draft.zip", draft=True)
    assert result["kind"] == "draft" and result["final_acceptance"] is False
    with ZipFile(result["path"]) as archive:
        names = archive.namelist()
        assert "chu_de_05/.env.example" in names
        assert "chu_de_05/evidence/TC-01/logs.txt" in names
        assert archive.read("chu_de_05/evidence/extension/integration_changes.patch") == (root / "evidence/extension/integration_changes.patch").read_bytes()
        assert not any(name.endswith((".db", ".env", ".env.local")) or "runtime/" in name or "__pycache__" in name for name in names)
        manifest = json.loads(archive.read("chu_de_05/PACKAGING_MANIFEST.json"))
        assert manifest["kind"] == "draft" and manifest["blockers"]


def test_final_package_is_blocked_while_report_and_checks_missing(tmp_path):
    with pytest.raises(ValueError, match="Chưa đủ điều kiện"):
        package(tmp_path, tmp_path / "submission.zip")
    assert not (tmp_path / "submission.zip").exists()


def test_existing_package_is_not_overwritten(tmp_path):
    target = tmp_path / "old.zip"
    target.write_bytes(b"keep")
    with pytest.raises(FileExistsError):
        package(tmp_path, target, draft=True)
    assert target.read_bytes() == b"keep"


def test_failed_write_does_not_publish_partial_package(tmp_path, monkeypatch):
    root = tmp_path / "project"
    root.mkdir()
    (root / "README.md").write_text("source", encoding="utf-8")
    def fail(*args, **kwargs):
        raise OSError("simulated write failure")
    monkeypatch.setattr(ZipFile, "write", fail)
    with pytest.raises(OSError, match="write failure"):
        package(root, tmp_path / "draft.zip", draft=True)
    assert not (tmp_path / "draft.zip").exists()
    assert not list(tmp_path.glob(".pack-*.zip"))


def test_final_checks_unfinished_transitive_inputs(tmp_path):
    plan = tmp_path / "plan/IMPLEMENTATION_PLAN.csv"
    plan.parent.mkdir()
    with plan.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=["Mã việc", "Trạng thái", "Chờ để bắt đầu", "Chờ để nghiệm thu"])
        writer.writeheader()
        for task, status, dependency in [("FINAL01", "Hoàn thành", "EXTH"), ("M05", "Hoàn thành", "—"),
                                         ("EXTH", "Chưa bắt đầu", "—")]:
            writer.writerow({"Mã việc": task, "Trạng thái": status, "Chờ để bắt đầu": dependency, "Chờ để nghiệm thu": "—"})
    assert any("EXTH" in error for error in final_blockers(tmp_path))
    with pytest.raises(ValueError, match="EXTH"):
        package(tmp_path, tmp_path.parent / "blocked.zip")


def test_invalid_pdf_does_not_count_as_final_report(tmp_path):
    path = tmp_path / "report/BAO_CAO_CHU_DE_5.pdf"
    path.parent.mkdir()
    path.write_text("not a PDF", encoding="utf-8")
    assert any("header" in error for error in final_blockers(tmp_path))


def test_package_keeps_runtime_readme_but_no_runtime_database(tmp_path):
    root = tmp_path / "source"
    (root / "runtime").mkdir(parents=True)
    (root / "runtime/README.md").write_text("runtime guide", encoding="utf-8")
    (root / "runtime/default").mkdir()
    (root / "runtime/default/academic.db").write_text("local data", encoding="utf-8")
    result = package(root, tmp_path / "draft.zip", draft=True)
    with ZipFile(result["path"]) as archive:
        assert "chu_de_05/runtime/README.md" in archive.namelist()
        assert not any(name.endswith(".db") for name in archive.namelist())


def test_output_inside_source_is_rejected(tmp_path):
    with pytest.raises(ValueError, match="ngoài thư mục source"):
        package(tmp_path, tmp_path / "evidence/draft.zip", draft=True)
    assert not (tmp_path / "evidence/draft.zip").exists()


def test_windows_case_local_environment_is_not_packaged(tmp_path):
    root = tmp_path / "source"
    (root / "services").mkdir(parents=True)
    (root / "services/.ENV.json").write_text("local settings", encoding="utf-8")
    (root / "README.md").write_text("readme", encoding="utf-8")
    result = package(root, tmp_path / "draft.zip", draft=True)
    with ZipFile(result["path"]) as archive:
        assert not any(".ENV.json" in name for name in archive.namelist())


def test_truncated_plan_row_is_blocked_instead_of_crashing(tmp_path):
    plan = tmp_path / "plan/IMPLEMENTATION_PLAN.csv"
    plan.parent.mkdir()
    plan.write_text("Mã việc,Trạng thái,Chờ để bắt đầu,Chờ để nghiệm thu\nFINAL01,Hoàn thành\n", encoding="utf-8-sig")
    assert any("thiếu/thừa ô" in reason for reason in final_blockers(tmp_path))
