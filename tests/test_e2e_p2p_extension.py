"""TV1 EXTP/FAILP: real four-app flow after frozen 3-app baseline; review pending."""
import httpx
import pytest

from p2p_support import P2PCluster, write_case


def test_notification_extension_four_real_services(tmp_path):
    request = dict(student_id="SV002", course_code="THHT02", semester="2026-1")
    with P2PCluster(tmp_path / "p2p4", notification=True) as cluster:
        before = cluster.snapshot()
        assert all(not rows for rows in before.values())
        response = cluster.request("POST", "academic", "/registrations", request)
        body = response.json()
        assert response.status_code == 201 and body["integration_status"] == "SUCCESS"
        assert [(d["target"], d["status"]) for d in body["deliveries"]] == [("lms", "SUCCESS"), ("finance", "SUCCESS"), ("notification", "SUCCESS")]
        assert all(d["http_status"] == 201 and d["error"] is None for d in body["deliveries"])
        after = cluster.snapshot(event_id=body["event_id"])
        assert all(len(rows) == 1 for rows in after.values())
        for rows in after.values():
            assert rows[0]["event_id"] == body["event_id"] and rows[0]["registration_id"] == body["registration_id"]
        notice = after["notification"][0]
        assert notice["recipient"] == "sv02@demo.example"
        assert notice["channel"] == "mock" and notice["status"] == "SIMULATED"
        assert notice["content"] == "Đã ghi nhận yêu cầu đăng ký THHT02, kỳ 2026-1."
        assert after["finance"][0]["amount"] == 1500000
        assert cluster.snapshot(registration_id=body["registration_id"]) == after
        duplicate = cluster.request("POST", "academic", "/registrations", request)
        assert duplicate.status_code == 409 and cluster.snapshot() == after
    write_case(cluster, "TC-03", request, response, before, after, relations=3)


def test_finance_down_still_delivers_lms_notification_and_no_auto_replay(tmp_path):
    request = dict(student_id="SV004", course_code="THHT01", semester="2026-1")
    with P2PCluster(tmp_path / "p2p4", notification=True) as cluster:
        before = cluster.snapshot()
        cluster.stop_service("finance")
        try:
            cluster.client.get(cluster.urls["finance"] + "/health", timeout=1)
        except httpx.RequestError as exc:
            health_error = type(exc).__name__
        else:
            raise AssertionError("Finance should be offline")
        response = cluster.request("POST", "academic", "/registrations", request)
        body = response.json()
        assert response.status_code == 200 and body["integration_status"] == "PARTIAL"
        assert [(d["target"], d["status"]) for d in body["deliveries"]] == [("lms", "SUCCESS"), ("finance", "FAILED"), ("notification", "SUCCESS")]
        assert body["deliveries"][1]["error"] in ("CONNECTION_ERROR", "TIMEOUT")
        assert body["deliveries"][1]["http_status"] is None
        query = {"event_id": body["event_id"]}
        while_down = {name: cluster.request("GET", name, cluster.endpoints[name], params=query).json()["items"]
                      for name in ("academic", "lms", "notification")}
        assert all(len(rows) == 1 for rows in while_down.values())
        for rows in while_down.values():
            assert rows[0]["event_id"] == body["event_id"]
            assert rows[0]["registration_id"] == body["registration_id"]
        assert while_down["academic"][0]["integration_status"] == "PARTIAL"
        assert while_down["notification"][0]["recipient"] == "sv04@demo.example"
        assert while_down["notification"][0]["status"] == "SIMULATED"
        assert while_down["notification"][0]["channel"] == "mock"
        assert while_down["notification"][0]["content"] == "Đã ghi nhận yêu cầu đăng ký THHT01, kỳ 2026-1."
        cluster.start_service("finance")
        after = cluster.snapshot(**query)
        assert after["finance"] == [] and all(len(after[name]) == 1 for name in while_down)
        assert cluster.request("POST", "academic", "/registrations", request).status_code == 409
        assert cluster.snapshot(**query) == after
    write_case(cluster, "TC-06", request, response, before, after, health_finance_down=health_error,
               while_down=while_down, recovery="Finance healthy again; invoice still absent; no automatic replay")


@pytest.mark.parametrize("offline", ["lms", "notification"])
def test_other_target_down_does_not_suppress_remaining_deliveries(tmp_path, offline):
    request = dict(student_id="SV003", course_code="THHT03", semester="2026-1")
    with P2PCluster(tmp_path / "p2p4", notification=True) as cluster:
        before = cluster.snapshot()
        cluster.stop_service(offline)
        response = cluster.request("POST", "academic", "/registrations", request)
        body = response.json()
        assert response.status_code == 200 and body["integration_status"] == "PARTIAL"
        assert [d["target"] for d in body["deliveries"]] == ["lms", "finance", "notification"]
        for delivery in body["deliveries"]:
            assert delivery["status"] == ("FAILED" if delivery["target"] == offline else "SUCCESS")
        cluster.start_service(offline)
        after = cluster.snapshot(event_id=body["event_id"])
        assert after[offline] == []
        assert all(len(rows) == 1 for name, rows in after.items() if name != offline)
        assert after["finance"][0]["amount"] == 2200000
    write_case(cluster, f"negative/{offline}_down", request, response, before, after, offline=offline)
