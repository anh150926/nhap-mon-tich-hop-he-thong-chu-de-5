"""CFG01 tests: settings, real HTTP adapter outcomes, and structured logging."""
import json
import logging
from unittest.mock import Mock

import pytest
import requests

from common.config import PROJECT_ROOT, load_settings
from common.http_client import post_json
from common.logger import JsonFormatter, get_logger


def test_settings_defaults_and_paths():
    settings = load_settings({})
    assert settings["arch"] == "P2P"
    assert settings["enable_notification"] is False
    assert settings["runtime_dir"] == PROJECT_ROOT / "runtime/p2p_3app"
    assert settings["academic_db_path"].name == "academic.db"
    assert settings["hub_timeout_seconds"] >= 3 * settings["target_timeout_seconds"] + 1


def test_settings_support_tv2_url_and_runtime_conventions(tmp_path):
    settings = load_settings({"ARCH": "P2P", "LMS_BASE_URL": "http://localhost:9002/", "RUNTIME_DIR": str(tmp_path)})
    assert settings["lms_url"] == "http://localhost:9002"
    assert settings["academic_db_path"] == tmp_path / "academic.db"
    assert load_settings({"ARCH": "HUB", "ENABLE_NOTIFICATION": "1"})["runtime_dir"].name == "hub_4app"


def test_hub_mode_does_not_depend_on_downstream_urls():
    settings = load_settings({"ARCH": "HUB", "LMS_URL": "invalid", "LMS_BASE_URL": "different", "FINANCE_URL": "not-a-url"})
    assert "lms_url" not in settings and "finance_url" not in settings and "notification_url" not in settings
    assert settings["hub_url"] == "http://127.0.0.1:8000"


@pytest.mark.parametrize("changes", [
    {"ARCH": "invalid"}, {"ENABLE_NOTIFICATION": "true"},
    {"TARGET_TIMEOUT_SECONDS": "0"}, {"TARGET_TIMEOUT_SECONDS": "nan"},
    {"HUB_TIMEOUT_SECONDS": "2"}, {"HUB_TIMEOUT_SECONDS": "inf"},
    {"HUB_TARGET_TIMEOUT": "4", "HUB_TIMEOUT_SECONDS": "8"},
    {"LMS_URL": "ftp://localhost"}, {"HUB_URL": "http://localhost:99999"},
    {"LMS_URL": "http://localhost:8002?a=b"}, {"ACADEMIC_SEMESTERS": " , "},
    {"LMS_URL": "http://localhost:8002", "LMS_BASE_URL": "http://localhost:9002"},
])
def test_invalid_settings_fail_early(changes):
    with pytest.raises(ValueError):
        load_settings(changes)


@pytest.mark.parametrize("exception, code", [
    (requests.Timeout(), "TIMEOUT"), (requests.ConnectionError(), "CONNECTION_ERROR"),
    (requests.RequestException(), "REQUEST_ERROR"),
])
def test_http_failure_has_no_retry_or_invented_http_status(monkeypatch, exception, code):
    request = Mock(side_effect=exception)
    monkeypatch.setattr(requests, "post", request)
    result = post_json("http://localhost:1/invoices", {"event_id": "id"}, 2)
    assert result["status"] == "FAILED"
    assert result["http_status"] is None and result["error"] == code
    assert result["duration_ms"] >= 0
    request.assert_called_once_with("http://localhost:1/invoices", json={"event_id": "id"}, timeout=2, allow_redirects=False)


@pytest.mark.parametrize("status, body, expected_status, error", [
    (201, {"status": "CREATED"}, "SUCCESS", None),
    (200, [], "FAILED", "INVALID_RESPONSE"),
    (422, {"error": {"code": "PRICE_NOT_FOUND"}}, "FAILED", "PRICE_NOT_FOUND"),
    (500, {"error": "upstream"}, "FAILED", "HTTP_500"),
    (307, {}, "FAILED", "HTTP_307"),
])
def test_http_status_and_target_errors(monkeypatch, status, body, expected_status, error):
    response = Mock(status_code=status)
    response.json.return_value = body
    context = Mock()
    context.__enter__ = Mock(return_value=response)
    context.__exit__ = Mock(return_value=False)
    monkeypatch.setattr(requests, "post", Mock(return_value=context))
    result = post_json("http://localhost:1/test", {}, 2)
    assert (result["status"], result["http_status"], result["error"]) == (expected_status, status, error)


def test_non_json_http_response(monkeypatch):
    response = Mock(status_code=200)
    response.json.side_effect = ValueError("HTML instead of JSON")
    context = Mock()
    context.__enter__ = Mock(return_value=response)
    context.__exit__ = Mock(return_value=False)
    monkeypatch.setattr(requests, "post", Mock(return_value=context))
    assert post_json("http://localhost:1/test", {}, 2)["error"] == "INVALID_RESPONSE"


def test_logger_keeps_event_id_and_does_not_duplicate_handlers():
    logger = get_logger("test.academic")
    count = len(logger.handlers)
    assert get_logger("test.academic") is logger and len(logger.handlers) == count
    record = logging.LogRecord("test", logging.INFO, __file__, 1, "sent %s", ("lms",), None)
    record.event_id = "event-123"
    entry = json.loads(JsonFormatter().format(record))
    assert entry["event_id"] == "event-123" and entry["message"] == "sent lms"
    assert entry["timestamp"].endswith("+00:00")
