"""Direct baseline adapters: LMS + Finance only (P2P01). EXTP comes later."""
from common.config import load_settings
from common.http_client import post_json
from common.logger import get_logger
from services.academic.schemas import CourseRegisteredEvent


def dispatch_registration(event: dict[str, object], settings: dict[str, object] | None = None) -> dict[str, object]:
    config = load_settings() if settings is None else settings
    if config["enable_notification"]:
        raise ValueError("P2P Notification is not implemented before the E2EP baseline (EXTP)")
    CourseRegisteredEvent.model_validate(event)
    payload = event["payload"]
    ids = {key: event[key] for key in ("event_id", "registration_id")}
    # P2P owns adapters locally, without importing Hub's mappers.
    destinations = [
        ("lms", "/enrollments", dict(**ids, learner_code=payload["student_id"],
             class_id=payload["course_code"], full_name=payload["student_name"], semester=payload["semester"])),
        ("finance", "/invoices", dict(**ids, payer_id=payload["student_id"],
             course_ref=payload["course_code"], credits=payload["credits"], semester=payload["semester"])),
    ]
    deliveries = []
    logger = get_logger("academic.p2p")
    for target, endpoint, mapped in destinations:
        response = post_json(f"{config[target + '_url']}{endpoint}", mapped, config["target_timeout_seconds"])
        if response["status"] == "SUCCESS":
            body = response["body"]
            record_id, expected_status = ("enrollment_id", "ENROLLED") if target == "lms" else ("invoice_id", "CREATED")
            if (not isinstance(body, dict) or any(body.get(key) != value for key, value in ids.items())
                    or body.get("status") != expected_status or not isinstance(body.get(record_id), str) or not body[record_id].strip()):
                response = dict(response, status="FAILED", error="INVALID_RESPONSE")
        delivery = dict(target=target, **{key: response[key] for key in ("status", "http_status", "error", "duration_ms")})
        deliveries.append(delivery)
        logger.info("delivery=%s", delivery, extra={"event_id": event["event_id"]})
    successes = sum(item["status"] == "SUCCESS" for item in deliveries)
    status = "SUCCESS" if successes == len(deliveries) else "PARTIAL" if successes else "FAILED"
    return dict(**ids, integration_status=status, deliveries=deliveries)
