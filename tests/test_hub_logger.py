"""Tests for the persistent Hub delivery logger (TV3 / LOG01)."""
from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

import pytest

from hub import logger


def test_records_and_filters_deliveries_by_event(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    db_path = tmp_path / "hub_logs.db"
    monkeypatch.setenv("HUB_LOG_DB_PATH", str(db_path))

    logger.record_delivery("evt-1", "lms", "SUCCESS", 201, None, 12)
    logger.record_delivery("evt-1", "lms", "FAILED", None, "TIMEOUT", 5)
    logger.record_delivery("evt-2", "finance", "SUCCESS", 200, None, 3)

    all_rows = logger.list_deliveries()
    evt1_rows = logger.list_deliveries("evt-1")
    assert len(all_rows) == 3
    assert len(evt1_rows) == 2
    assert evt1_rows[0]["http_status"] == 201
    assert evt1_rows[1]["http_status"] is None
    assert evt1_rows[1]["error"] == "TIMEOUT"
    assert all(row["duration_ms"] >= 0 for row in all_rows)
    assert all("+00:00" in row["timestamp"] for row in all_rows)


def test_logs_survive_reinitialization_and_keep_repeated_attempts(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    db_path = tmp_path / "hub_logs.db"
    monkeypatch.setenv("HUB_LOG_DB_PATH", str(db_path))
    logger.record_delivery("evt-repeat", "lms", "FAILED", None, "CONNECTION_ERROR", 1)

    # Calling the module again simulates a service restart with the same DB path.
    logger.record_delivery("evt-repeat", "lms", "SUCCESS", 200, None, 4)
    rows = logger.list_deliveries("evt-repeat")

    assert [row["status"] for row in rows] == ["FAILED", "SUCCESS"]
    assert len(rows) == 2


def test_logger_uses_runtime_dir_when_explicit_db_path_is_unset(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    runtime_dir = tmp_path / "profile"
    monkeypatch.delenv("HUB_LOG_DB_PATH", raising=False)
    monkeypatch.setenv("RUNTIME_DIR", str(runtime_dir))
    monkeypatch.delenv("DEMO_DATA_DIR", raising=False)

    logger.record_delivery("evt-runtime", "hub", "FAILED", None, "TIMEOUT", 0)

    assert (runtime_dir / "hub_logs.db").exists()


def test_rejects_negative_duration(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("HUB_LOG_DB_PATH", str(tmp_path / "hub_logs.db"))
    with pytest.raises(ValueError, match="non-negative"):
        logger.record_delivery("evt-bad", "lms", "FAILED", None, "TIMEOUT", -1)


def test_database_errors_are_reported_without_raising(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    db_path = tmp_path / "hub_logs.db"
    db_path.mkdir()
    monkeypatch.setenv("HUB_LOG_DB_PATH", str(db_path))

    logger.record_delivery("evt-db-error", "lms", "FAILED", None, "ERROR", 1)
    assert "Hub delivery log write failed" in capsys.readouterr().err
