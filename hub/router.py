"""Tiếp nhận route, gọi mapper và HTTP client; kiểm tra ACK và bắt lỗi riêng từng đích.

Chủ trì: TV2. Mã việc: HUB01.
"""

import json
import math
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

import httpx

from hub import transformers
from common.config import resolve_service_url

ROUTES_FILE = Path(__file__).resolve().parent / "routes.json"
DEFAULT_TIMEOUT_SECONDS = 2.0

DEFAULT_BASE_URLS = {
    "lms": "http://127.0.0.1:8002",
    "finance": "http://127.0.0.1:8003",
    "notification": "http://127.0.0.1:8004",
}

REQUIRED_BASELINE_TARGETS = {"lms", "finance"}

TARGET_ACK_RULES: dict[str, dict[str, str]] = {
    "lms": {"id_field": "enrollment_id", "status": "ENROLLED"},
    "finance": {"id_field": "invoice_id", "status": "CREATED"},
    "notification": {"id_field": "notification_id", "status": "SIMULATED"},
}

# Bộ nhớ đệm dùng tạm khi hub/logger.py của TV3 còn ở trạng thái khung (NotImplementedError)
_fallback_logs: list[dict[str, Any]] = []


def _get_target_base_url(target: str, override_urls: Optional[dict[str, str]] = None) -> str:
    if override_urls and target in override_urls:
        return resolve_service_url(target, {f"{target.upper()}_URL": override_urls[target]})
    return resolve_service_url(target, default_url=DEFAULT_BASE_URLS.get(target))


def _get_timeout_seconds() -> float:
    raw = os.getenv("HUB_TARGET_TIMEOUT") or os.getenv("TARGET_TIMEOUT_SECONDS")
    if not raw:
        return DEFAULT_TIMEOUT_SECONDS
    value = float(raw)
    if not math.isfinite(value) or value <= 0:
        raise ValueError("Timeout phải hữu hạn và lớn hơn 0")
    return value


def _validate_routes(
    active_routes: list[dict[str, Any]], require_baseline: bool = True
) -> list[dict[str, Any]]:
    if not isinstance(active_routes, list) or not active_routes:
        raise ValueError("Cấu hình route không hợp lệ: không có đích nào đang bật.")

    seen_targets: set[str] = set()
    normalized_routes = []
    for route in active_routes:
        if not isinstance(route, dict):
            raise ValueError("Mỗi route phải là một JSON object.")
        target = route.get("target")
        if not isinstance(target, str) or not target.strip():
            raise ValueError("Cấu hình route thiếu tên target hợp lệ.")
        normalized = target.strip()
        if normalized in seen_targets:
            raise ValueError(f"Cấu hình route bị trùng target: {normalized}")
        seen_targets.add(normalized)
        endpoint, mapper = route.get("endpoint"), route.get("mapper")
        if (not isinstance(endpoint, str) or not endpoint.startswith("/")
                or endpoint.startswith("//") or any(char.isspace() for char in endpoint)):
            raise ValueError(f"Route {normalized} thiếu endpoint bắt đầu bằng / hợp lệ.")
        if not isinstance(mapper, str) or not mapper.strip():
            raise ValueError(f"Route {normalized} thiếu mapper hợp lệ.")
        normalized_routes.append(dict(route, target=normalized, endpoint=endpoint, mapper=mapper.strip()))

    if require_baseline:
        missing = sorted(REQUIRED_BASELINE_TARGETS - seen_targets)
        if missing:
            raise ValueError(
                f"Cấu hình route thiếu đích baseline bắt buộc: {', '.join(missing)}"
            )

    return normalized_routes


def _is_notification_enabled() -> bool:
    raw = os.getenv("ENABLE_NOTIFICATION", "0").strip()
    if raw not in {"0", "1"}:
        raise ValueError("ENABLE_NOTIFICATION must be 0/1")
    return raw == "1"


def load_routes(event_type: str, routes_path: Path = ROUTES_FILE) -> list[dict[str, Any]]:
    try:
        with open(routes_path, "r", encoding="utf-8-sig") as f:
            data = json.load(f)
    except (OSError, ValueError) as exc:
        raise ValueError(f"Không đọc được cấu hình route: {exc}") from exc
    if not isinstance(data, dict) or not isinstance(data.get("routes"), dict):
        raise ValueError("Cấu hình routes phải là một JSON object.")
    routes_by_event = data.get("routes", {})
    raw_routes = routes_by_event.get(event_type, []) if isinstance(routes_by_event, dict) else []
    if (not isinstance(raw_routes, list)
            or any(not isinstance(r, dict) or type(r.get("enabled")) is not bool for r in raw_routes)):
        raise ValueError("Danh sách route không hợp lệ; enabled phải là boolean.")
    notification_enabled = _is_notification_enabled()
    active = [
        r
        for r in raw_routes
        if r.get("enabled", False)
        and (str(r.get("target", "")).strip() != "notification" or notification_enabled)
    ]
    active = _validate_routes(active, require_baseline=(event_type == "COURSE_REGISTERED"))
    if notification_enabled and event_type == "COURSE_REGISTERED" and not any(r["target"] == "notification" for r in active):
        raise ValueError("ENABLE_NOTIFICATION=1 nhưng thiếu route notification đang bật.")
    return active

def _validate_target_ack(
    target: str,
    resp: httpx.Response,
    expected_event_id: str,
    expected_registration_id: str,
) -> tuple[bool, Optional[str]]:
    """Kiểm tra phản hồi HTTP 2xx đúng contract ACK; sai trả INVALID_RESPONSE."""
    rule = TARGET_ACK_RULES.get(target)
    if rule is None:
        return False, "INVALID_RESPONSE"

    try:
        body = resp.json()
    except Exception:
        return False, "INVALID_RESPONSE"

    if not isinstance(body, dict):
        return False, "INVALID_RESPONSE"

    if body.get("event_id") != expected_event_id:
        return False, "INVALID_RESPONSE"

    if body.get("registration_id") != expected_registration_id:
        return False, "INVALID_RESPONSE"

    record_id = body.get(rule["id_field"])
    if not isinstance(record_id, str) or not record_id.strip():
        return False, "INVALID_RESPONSE"

    if body.get("status") != rule["status"]:
        return False, "INVALID_RESPONSE"

    return True, None


def _write_log(
    event_id: str,
    target: str,
    status: str,
    http_status: Optional[int],
    error: Optional[str],
    duration_ms: int,
) -> None:
    try:
        from hub.logger import record_delivery

        record_delivery(
            event_id=event_id,
            target=target,
            status=status,
            http_status=http_status,
            error=error,
            duration_ms=duration_ms,
        )
        return
    except (ImportError, AttributeError, NotImplementedError):
        pass
    except Exception as exc:
        print(
            f"[HUB][LOGGER_ERROR] Không thể ghi log bền vững (event_id={event_id}, target={target}): {exc}",
            file=sys.stderr,
        )

    _fallback_logs.append(
        {
            "event_id": event_id,
            "target": target,
            "status": status,
            "http_status": http_status,
            "error": error,
            "duration_ms": duration_ms,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
    )


def get_delivery_logs(event_id: Optional[str] = None) -> list[dict[str, Any]]:
    try:
        from hub.logger import list_deliveries

        return list_deliveries(event_id=event_id)
    except (ImportError, AttributeError, NotImplementedError):
        pass
    except Exception as exc:
        print(
            f"[HUB][LOGGER_ERROR] Không thể đọc log bền vững (event_id={event_id}): {exc}",
            file=sys.stderr,
        )

    if event_id:
        return [item for item in _fallback_logs if item["event_id"] == event_id]
    return list(_fallback_logs)


def route_registration_event(
    event: dict[str, object],
    routes: Optional[list[dict[str, Any]]] = None,
    http_client: Optional[httpx.Client] = None,
    base_urls: Optional[dict[str, str]] = None,
) -> dict[str, object]:
    """Định tuyến và tổng hợp SUCCESS/PARTIAL/FAILED."""
    event_id = str(event["event_id"])
    registration_id = str(event["registration_id"])
    event_type = str(event.get("event_type", "COURSE_REGISTERED"))

    if routes is not None:
        active_routes = _validate_routes(routes, require_baseline=False)
    else:
        active_routes = load_routes(event_type)

    timeout_sec = _get_timeout_seconds()
    # Resolve all configuration before the first side effect at any destination.
    destinations = [(route, f"{_get_target_base_url(route['target'], base_urls)}{route['endpoint']}")
                    for route in active_routes]
    deliveries: list[dict[str, Any]] = []
    owns_client = http_client is None
    client = http_client or httpx.Client(timeout=timeout_sec)

    try:
        for route, target_url in destinations:
            target = str(route["target"]).strip()
            mapper_name = str(route["mapper"])

            start = time.perf_counter()
            status = "FAILED"
            http_status: Optional[int] = None
            error: Optional[str] = None

            try:
                mapper_fn = transformers.MAPPERS.get(mapper_name) or getattr(
                    transformers, mapper_name, None
                )
                if mapper_fn is None:
                    raise ValueError(f"Không tìm thấy mapper: {mapper_name}")

                mapped_payload = mapper_fn(event)
                resp = client.post(target_url, json=mapped_payload, timeout=timeout_sec)
                http_status = resp.status_code

                if 200 <= resp.status_code < 300:
                    is_valid_ack, ack_error = _validate_target_ack(
                        target, resp, event_id, registration_id
                    )
                    if is_valid_ack:
                        status = "SUCCESS"
                    else:
                        status = "FAILED"
                        error = ack_error
                else:
                    try:
                        err_body = resp.json()
                        code = (
                            err_body.get("error", {}).get("code")
                            if isinstance(err_body, dict)
                            else None
                        )
                        error = (
                            code
                            if isinstance(code, str) and code.strip()
                            else f"HTTP_{resp.status_code}"
                        )
                    except Exception:
                        error = f"HTTP_{resp.status_code}"
            except httpx.TimeoutException:
                error = "TIMEOUT"
            except httpx.ConnectError:
                error = "CONNECTION_ERROR"
            except httpx.RequestError:
                error = "REQUEST_ERROR"
            except ValueError as exc:
                error = f"TRANSFORM_ERROR: {exc}"

            duration_ms = int((time.perf_counter() - start) * 1000)
            _write_log(event_id, target, status, http_status, error, duration_ms)

            deliveries.append(
                {
                    "target": target,
                    "status": status,
                    "http_status": http_status,
                    "error": error,
                    "duration_ms": duration_ms,
                }
            )
    finally:
        if owns_client:
            client.close()

    success_count = sum(1 for d in deliveries if d["status"] == "SUCCESS")
    total_count = len(deliveries)

    if total_count > 0 and success_count == total_count:
        integration_status = "SUCCESS"
    elif success_count > 0:
        integration_status = "PARTIAL"
    else:
        integration_status = "FAILED"

    return {
        "event_id": event_id,
        "registration_id": registration_id,
        "integration_status": integration_status,
        "deliveries": deliveries,
    }
