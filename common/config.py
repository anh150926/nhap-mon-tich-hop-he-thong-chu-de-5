"""Validated demo settings (TV1/CFG01); importing has no side effects."""
from __future__ import annotations

import math
import os
from pathlib import Path
from urllib.parse import urlsplit

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SERVICE_PORTS = {"academic": 8001, "lms": 8002, "finance": 8003, "notification": 8004, "hub": 8000}


def resolve_service_url(service: str, environ: dict[str, str] | None = None,
                        default_url: str | None = None) -> str:
    """Share URL/alias validation between senders and the reconciliation reader."""
    env = os.environ if environ is None else environ
    key, alias = f"{service.upper()}_URL", f"{service.upper()}_BASE_URL"
    if key in env and alias in env and env[key].rstrip("/") != env[alias].rstrip("/"):
        raise ValueError(f"{key} and {alias} disagree")
    if default_url is None:
        if service not in SERVICE_PORTS:
            raise ValueError(f"Unknown service: {service}")
        default_url = f"http://127.0.0.1:{SERVICE_PORTS[service]}"
    url = env.get(alias, env.get(key, default_url)).rstrip("/")
    parsed = urlsplit(url)
    if (parsed.scheme not in ("http", "https") or not parsed.hostname or parsed.query
            or parsed.fragment or parsed.username is not None or parsed.password is not None
            or any(char.isspace() for char in url)):
        raise ValueError(f"Invalid service URL: {key}")
    try:
        parsed.port
    except ValueError as exc:
        raise ValueError(f"Invalid port: {key}") from exc
    return url


def load_settings(environ: dict[str, str] | None = None) -> dict[str, object]:
    """Read process environment. .env examples are not loaded implicitly."""
    env = os.environ if environ is None else environ
    arch = env.get("ARCH", "P2P").strip().upper()
    flag = env.get("ENABLE_NOTIFICATION", "0").strip()
    if arch not in ("P2P", "HUB") or flag not in ("0", "1"):
        raise ValueError("ARCH must be P2P/HUB and ENABLE_NOTIFICATION must be 0/1")

    def positive_number(key: str, default: str) -> float:
        value = float(env.get(key, default))
        if not math.isfinite(value) or value <= 0:
            raise ValueError(f"{key} must be a finite positive number")
        return value

    def local_path(value: str) -> Path:
        path = Path(value)
        return path if path.is_absolute() else PROJECT_ROOT / path

    settings: dict[str, object] = {"arch": arch, "enable_notification": flag == "1"}
    for service in SERVICE_PORTS:
        if arch == "HUB" and service not in ("academic", "hub"):
            continue  # Academic/HUB does not read or validate downstream addresses.
        settings[f"{service}_url"] = resolve_service_url(service, env)

    target_timeout = positive_number("TARGET_TIMEOUT_SECONDS", "2")
    hub_target_timeout = positive_number("HUB_TARGET_TIMEOUT", "2")
    hub_timeout = positive_number("HUB_TIMEOUT_SECONDS", "8")
    if hub_timeout < 3 * max(target_timeout, hub_target_timeout) + 1:
        raise ValueError("HUB_TIMEOUT_SECONDS must cover three target timeouts plus one second")
    profile = env.get("DEMO_PROFILE", f"{arch.lower()}_{'4' if flag == '1' else '3'}app")
    runtime = local_path(env.get("DEMO_DATA_DIR", env.get("RUNTIME_DIR", f"runtime/{profile}")))
    semesters = tuple(part.strip() for part in env.get("ACADEMIC_SEMESTERS", "2026-1,2026-2").split(",") if part.strip())
    if not semesters:
        raise ValueError("ACADEMIC_SEMESTERS must contain at least one semester")
    settings.update(
        target_timeout_seconds=target_timeout, hub_target_timeout_seconds=hub_target_timeout, hub_timeout_seconds=hub_timeout,
        runtime_dir=runtime,
        academic_db_path=local_path(env["ACADEMIC_DB_PATH"]) if env.get("ACADEMIC_DB_PATH") else runtime / "academic.db",
        seed_file=local_path(env.get("SEED_FILE", "data/seed_data.json")),
        academic_semesters=semesters,
    )
    return settings
