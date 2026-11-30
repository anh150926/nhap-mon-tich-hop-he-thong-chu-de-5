"""One HTTP POST per call with explicit timeout, no redirects/retry (CFG01)."""
import math
import time

import requests


def post_json(url: str, payload: dict[str, object], timeout_seconds: float) -> dict[str, object]:
    if not math.isfinite(timeout_seconds) or timeout_seconds <= 0:
        raise ValueError("timeout_seconds must be finite and positive")
    start = time.perf_counter()
    result: dict[str, object] = dict(status="FAILED", http_status=None, error=None, body=None)
    try:
        with requests.post(url, json=payload, timeout=timeout_seconds, allow_redirects=False) as response:
            result["http_status"] = response.status_code
            try:
                body = response.json()
            except ValueError:
                body = None
            result["body"] = body
            if 200 <= response.status_code < 300:
                if isinstance(body, dict):
                    result.update(status="SUCCESS", error=None)
                else:
                    result["error"] = "INVALID_RESPONSE"
            else:
                error = body.get("error") if isinstance(body, dict) else None
                code = error.get("code") if isinstance(error, dict) else None
                result["error"] = code if isinstance(code, str) and code else f"HTTP_{response.status_code}"
    except requests.Timeout:
        result["error"] = "TIMEOUT"
    except requests.ConnectionError:
        result["error"] = "CONNECTION_ERROR"
    except requests.RequestException:
        result["error"] = "REQUEST_ERROR"
    result["duration_ms"] = round((time.perf_counter() - start) * 1000)
    return result
