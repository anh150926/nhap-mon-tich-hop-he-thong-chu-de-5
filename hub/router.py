"""Tiếp nhận route, gọi mapper và HTTP client; bắt lỗi riêng từng đích.

Chủ trì: TV2. Mã việc: HUB01.
"""

import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

import httpx

from hub import transformers

ROUTES_FILE = Path(__file__).resolve().parent / "routes.json"
DEFAULT_TIMEOUT_SECONDS = 2.0

DEFAULT_BASE_URLS = {
    "lms": "http://127.0.0.1:8002",
    "finance": "http://127.0.0.1:8003",
    "notification": "http://127.0.0.1:8004",
}

# Bộ nhớ đệm dùng tạm khi hub/logger.py của TV3 còn ở trạng thái khung (NotImplementedError)
_fallback_logs: list[dict[str, Any]] = []


def _get_target_base_url(target: str, override_urls: Optional[dict[str, str]] = None) -> str:
    if override_urls and target in override_urls:
        return override_urls[target].rstrip("/")
    env_key = f"{target.upper()}_BASE_URL"
    default_url = DEFAULT_BASE_URLS.get(target, "")
    return os.getenv(env_key, default_url).rstrip("/")


def load_routes(event_type: str, routes_path: Path = ROUTES_FILE) -> list[dict[str, Any]]:
    with open(routes_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    routes_by_event = data.get("routes", {})
    raw_routes = routes_by_event.get(event_type, []) if isinstance(routes_by_event, dict) else []
    return [r for r in raw_routes if r.get("enabled", False)]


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
            f"[HUB][LOGGER_ERROR] Lỗi ghi log event_id={event_id}, target={target}: {exc}",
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

    active_routes = routes if routes is not None else load_routes(event_type)
    timeout_sec = float(os.getenv("HUB_TARGET_TIMEOUT", str(DEFAULT_TIMEOUT_SECONDS)))

    deliveries: list[dict[str, Any]] = []
    owns_client = http_client is None
    client = http_client or httpx.Client(timeout=timeout_sec)

    try:
        for route in active_routes:
            target = str(route["target"])
            endpoint = str(route["endpoint"])
            mapper_name = str(route["mapper"])
            target_url = f"{_get_target_base_url(target, base_urls)}{endpoint}"

            start = time.perf_counter()
            status = "FAILED"
            http_status: Optional[int] = None
            error: Optional[str] = None

            try:
                mapper_fn = transformers.MAPPERS.get(mapper_name) or getattr(transformers, mapper_name, None)
                if mapper_fn is None:
                    raise ValueError(f"Không tìm thấy mapper: {mapper_name}")

                mapped_payload = mapper_fn(event)
                resp = client.post(target_url, json=mapped_payload, timeout=timeout_sec)
                http_status = resp.status_code

                if 200 <= resp.status_code < 300:
                    status = "SUCCESS"
                else:
                    try:
                        err_body = resp.json()
                        error = err_body.get("error", {}).get("code") or f"HTTP_{resp.status_code}"
                    except Exception:
                        error = f"HTTP_{resp.status_code}"
            except httpx.TimeoutException:
                error = "TIMEOUT"
            except httpx.RequestError:
                error = "CONNECTION_ERROR"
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