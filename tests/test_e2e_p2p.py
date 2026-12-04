"""TV1/E2EP: real P2P baseline and TC-09; EXTP/FAILP follow reviewed baseline."""
import json
from pathlib import Path

import pytest

from p2p_support import P2PCluster, ROOT, write_case

CASES = json.loads((ROOT / "data/test_cases.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("index", [0, 1, 2])
def test_p2p_three_real_apps_and_invoice(tmp_path, index):
    case = CASES["valid_registrations"][index]
    request, expected = case["request"], case["expected"]
    with P2PCluster(tmp_path / "p2p") as cluster:
        before = cluster.snapshot()
        assert all(not rows for rows in before.values())
        response = cluster.request("POST", "academic", "/registrations", request)
        assert response.status_code == 201, response.text
        body = response.json()
        assert body["integration_status"] == "SUCCESS"
        assert [(d["target"], d["status"], d["http_status"]) for d in body["deliveries"]] == [("lms", "SUCCESS", 201), ("finance", "SUCCESS", 201)]
        assert all(d["error"] is None for d in body["deliveries"])
        after = cluster.snapshot(event_id=body["event_id"])
        assert all(len(records) == 1 for records in after.values())
        academic, lms, finance = (after[name][0] for name in ("academic", "lms", "finance"))
        for record in (academic, lms, finance):
            assert record["event_id"] == body["event_id"]
            assert record["registration_id"] == body["registration_id"]
        assert academic["integration_status"] == "SUCCESS"
        assert academic["student_id"] == lms["learner_code"] == finance["payer_id"] == request["student_id"]
        assert academic["course_code"] == lms["class_id"] == finance["course_ref"] == request["course_code"]
        assert academic["semester"] == lms["semester"] == finance["semester"] == request["semester"]
        assert lms["full_name"] == expected["student_name"] and lms["status"] == "ENROLLED"
        for key in ("credits", "unit_price", "amount", "currency"):
            assert finance[key] == expected[key]
        assert finance["status"] == "CREATED"
        by_registration = cluster.snapshot(registration_id=body["registration_id"])
        assert by_registration == after
    write_case(cluster, f"TC-01/{case['case_id']}", request, response, before, after, relations=2)


def test_p2p_invalid_and_duplicate_do_not_dispatch(tmp_path):
    request = CASES["valid_registrations"][0]["request"]
    with P2PCluster(tmp_path / "p2p") as cluster:
        created = cluster.request("POST", "academic", "/registrations", request)
        assert created.status_code == 201 and created.json()["integration_status"] == "SUCCESS"
        before = cluster.snapshot()
        response = cluster.request("POST", "academic", "/registrations", request)
        assert response.status_code == 409
        assert response.json()["error"]["code"] == "REGISTRATION_EXISTS"
        assert response.json()["event_id"] == created.json()["event_id"]
        invalid_requests = [case["request"] for case in CASES["invalid_registrations"]]
        invalid_requests += [dict(request, credits=3), dict(request, amount=1), dict(request, student_id=True)]
        results = []
        for invalid in invalid_requests:
            result = cluster.request("POST", "academic", "/registrations", invalid)
            assert result.status_code == 422, (invalid, result.text)
            assert result.json()["error"]["code"] == "VALIDATION_ERROR"
            assert cluster.snapshot() == before, "Invalid input/duplicate caused persisted changes"
            results.append({"request": invalid, "http_status": result.status_code, "body": result.json()})
        after = cluster.snapshot()
    write_case(cluster, "TC-09/p2p", request, response, before, after, invalid_results=results)


def test_p2p_persisted_results_survive_service_restart(tmp_path):
    request = CASES["valid_registrations"][0]["request"]
    with P2PCluster(tmp_path / "p2p") as cluster:
        response = cluster.request("POST", "academic", "/registrations", request)
        assert response.status_code == 201 and response.json()["integration_status"] == "SUCCESS"
        before = cluster.snapshot()
        for name in ("academic", "lms", "finance"):
            cluster.stop_service(name)
            cluster.start_service(name)
        after = cluster.snapshot()
        assert before == after
        assert cluster.request("POST", "academic", "/registrations", request).status_code == 409
        assert cluster.snapshot() == after
    write_case(cluster, "persistence", request, response, before, after)


def test_p2p_missing_price_keeps_lms_and_saved_registration(tmp_path):
    seed = json.loads((ROOT / "data/seed_data.json").read_text(encoding="utf-8"))
    seed["tuition_rates"] = [rate for rate in seed["tuition_rates"] if (rate["course_code"], rate["semester"]) != ("THHT01", "2026-2")]
    seed_file = tmp_path / "missing-price.json"
    seed_file.write_text(json.dumps(seed, ensure_ascii=False), encoding="utf-8")
    request = dict(student_id="SV001", course_code="THHT01", semester="2026-2")
    with P2PCluster(tmp_path / "p2p", seed_file) as cluster:
        before = cluster.snapshot()
        response = cluster.request("POST", "academic", "/registrations", request)
        assert response.status_code == 200
        body = response.json()
        assert body["integration_status"] == "PARTIAL"
        assert [(d["target"], d["status"]) for d in body["deliveries"]] == [("lms", "SUCCESS"), ("finance", "FAILED")]
        assert body["deliveries"][1]["http_status"] == 422
        assert body["deliveries"][1]["error"] == "PRICE_NOT_FOUND"
        after = cluster.snapshot(event_id=body["event_id"])
        assert len(after["academic"]) == len(after["lms"]) == 1 and after["finance"] == []
        assert after["academic"][0]["integration_status"] == "PARTIAL"
    write_case(cluster, "missing_price", request, response, before, after,
               note="Valid Academic semester without a Finance price; not TC-09 validation or four-app FAILP")
