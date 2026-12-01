"""PACK01 preparation checks: exclude local secrets/runtime and prevent false final output."""
import json
from zipfile import ZipFile

import pytest

from tools.package_submission import package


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
