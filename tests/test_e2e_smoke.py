"""E2E00 infrastructure smoke: real services start, answer health, and are stopped."""

import json
import urllib.error
import urllib.request


def test_demo_profile_health_smoke(demo_cluster):
    services = ["academic", "lms", "finance"]
    if demo_cluster.profile.startswith("hub_"):
        services.insert(0, "hub")
    if demo_cluster.profile.endswith("_4app"):
        services.append("notification")

    outcomes = {service: demo_cluster.health(service) for service in services}

    url = f"http://127.0.0.1:{demo_cluster.base_port + 1}/registrations"
    payload = {"student_id": "SV001", "course_code": "THHT01", "semester": "2026-1"}
    request_data = urllib.request.Request(
        url, data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"}, method="POST",
    )
    try:
        with urllib.request.urlopen(request_data, timeout=8) as response:
            registration = {"status_code": response.status, "body": json.loads(response.read())}
    except urllib.error.HTTPError as response:
        registration = {"status_code": response.code, "body": json.loads(response.read())}
    demo_cluster.record_exchange("registration-smoke", {"method": "POST", "url": url, "body": payload}, registration)
    demo_cluster.event_id = registration["body"].get("event_id")
    demo_cluster.registration_id = registration["body"].get("registration_id")
    (demo_cluster.evidence / "smoke.json").write_text(
        json.dumps({"profile": demo_cluster.profile, "event_id": demo_cluster.event_id,
                    "registration_id": demo_cluster.registration_id, "health": outcomes},
                   ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    for service, result in outcomes.items():
        assert result["status_code"] == 200, f"{service} health failed: {result}"
        assert json.loads(result["body"])["status"] == "ok"
    assert registration["status_code"] == 201, f"Registration smoke failed: {registration}"
    assert registration["body"]["integration_status"] == "SUCCESS", registration
    assert demo_cluster.event_id and demo_cluster.registration_id
    expected = {"lms", "finance"} | ({"notification"} if demo_cluster.profile.endswith("_4app") else set())
    assert {item["target"] for item in registration["body"]["deliveries"]} == expected
    assert all(item["status"] == "SUCCESS" for item in registration["body"]["deliveries"])