"""Canonical-event client; no downstream URL or payload mapping (CLI01)."""
from common.config import load_settings
from common.http_client import post_json
from common.logger import get_logger
from services.academic.schemas import CourseRegisteredEvent


def _valid_hub_result(body: object, event: dict, http_status: int) -> bool:
    if not isinstance(body, dict) or any(body.get(key) != event[key] for key in ("event_id", "registration_id")):
        return False
    deliveries = body.get("deliveries")
    # Hub owns routes; this client validates delivery structure, not target names/count.
    if not isinstance(deliveries, list) or not deliveries:
        return False
    seen = set()
    for delivery in deliveries:
        required = {"target", "status", "http_status", "error", "duration_ms"}
        if not isinstance(delivery, dict) or not required.issubset(delivery):
            return False
        if not isinstance(delivery.get("target"), str) or not delivery["target"].strip() or delivery["target"] in seen:
            return False
        seen.add(delivery["target"])
        status, code = delivery.get("status"), delivery.get("http_status")
        duration = delivery.get("duration_ms")
        if type(duration) not in (int, float) or duration < 0 or duration != duration or duration == float("inf"):
            return False
        if status not in ("SUCCESS", "FAILED") or (code is not None and (type(code) is not int or not 100 <= code <= 599)):
            return False
        if status == "SUCCESS" and (code is None or not 200 <= code < 300 or delivery.get("error") is not None):
            return False
        if status == "FAILED" and (not isinstance(delivery.get("error"), str) or not delivery["error"]):
            return False
    count = sum(item["status"] == "SUCCESS" for item in deliveries)
    status = "SUCCESS" if count == len(deliveries) else "PARTIAL" if count else "FAILED"
    return body.get("integration_status") == status and http_status == (502 if status == "FAILED" else 200)


def send_registration_event(event: dict[str, object], settings: dict[str, object] | None = None) -> dict[str, object]:
    config = load_settings() if settings is None else settings
    CourseRegisteredEvent.model_validate(event)
    response = post_json(f"{config['hub_url']}/events/register", event, config["hub_timeout_seconds"])
    body, code = response["body"], response["http_status"]
    if _valid_hub_result(body, event, code):
        result = {key: body[key] for key in ("event_id", "registration_id", "integration_status", "deliveries")}
        result["http_status"] = 201 if body["integration_status"] == "SUCCESS" else code
    else:
        error = response["error"] or "INVALID_HUB_RESPONSE"
        result = dict(
            event_id=event["event_id"], registration_id=event["registration_id"],
            integration_status="FAILED", http_status=503 if code is None else 502,
            deliveries=[dict(target="hub", status="FAILED", http_status=code,
                             error=error, duration_ms=response["duration_ms"])],
        )
    get_logger("academic.hub").info("hub_status=%s", result["integration_status"], extra={"event_id": event["event_id"]})
    return result
