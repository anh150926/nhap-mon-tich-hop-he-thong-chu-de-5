"""Review regressions for CMP01 false-positive reconciliation."""
from copy import deepcopy
import sys

import pytest

from scripts import compare_results as compare


def valid_data():
    reg = dict(event_id="e", registration_id="r", student_id="SV001", course_code="THHT01",
               semester="2026-1", integration_status="SUCCESS")
    lms = dict(enrollment_id="l", event_id="e", registration_id="r", learner_code="SV001", class_id="THHT01", semester="2026-1", full_name="Sinh viên giả lập 01", status="ENROLLED")
    fin = dict(event_id="e", registration_id="r", payer_id="SV001", course_ref="THHT01", semester="2026-1",
               invoice_id="f", credits=3, unit_price=500000, amount=1500000, currency="VND", status="CREATED")
    noti = dict(notification_id="n", event_id="e", registration_id="r", recipient="sv01@demo.example", channel="mock",
                content="SV001 THHT01 2026-1", status="SIMULATED")
    logs = [dict(event_id="e", target=target, status="SUCCESS") for target in ("lms", "finance", "notification")]
    return dict(profile="hub_4app", registrations=[reg], enrollments=[lms], invoices=[fin], notifications=[noti], hub_logs=logs)


@pytest.mark.parametrize("fault", ["invalid_amount_type", "bool_credits", "wrong_seed_price", "wrong_recipient",
                                  "wrong_content", "wrong_channel", "failed_hub_log", "duplicate_target_record",
                                  "missing_event_id", "missing_registration_id", "empty_scope"])
def test_corrupt_results_cannot_be_accepted(fault):
    data=deepcopy(valid_data())
    assert compare.reconcile_records(**data)["summary"]["mismatched_registrations"]==0
    if fault=="invalid_amount_type":data["invoices"][0]["unit_price"]=None
    elif fault=="bool_credits":data["invoices"][0]["credits"]=True
    elif fault=="wrong_seed_price":data["invoices"][0].update(unit_price=1,amount=3)
    elif fault=="wrong_recipient":data["notifications"][0]["recipient"]="wrong@demo.example"
    elif fault=="wrong_content":data["notifications"][0]["content"]="unrelated"
    elif fault=="wrong_channel":data["notifications"][0]["channel"]="email"
    elif fault=="failed_hub_log":data["hub_logs"][0]["status"]="FAILED"
    elif fault=="duplicate_target_record":data["enrollments"].append(deepcopy(data["enrollments"][0]))
    elif fault=="missing_event_id":data["invoices"][0].pop("event_id")
    elif fault=="missing_registration_id":data["invoices"][0].pop("registration_id")
    else:data.update(registrations=[],enrollments=[],invoices=[],notifications=[],hub_logs=[])
    result=compare.reconcile_records(**data)["summary"]
    assert result["validation_errors"] or result["mismatched_registrations"] or any(result["orphan_event_ids"].values())


def test_strict_cli_rejects_empty_scope(tmp_path,monkeypatch):
    monkeypatch.setattr(compare,"fetch_and_reconcile",lambda **_:compare.reconcile_records(
        profile="p2p_3app",registrations=[],enrollments=[],invoices=[]))
    monkeypatch.setattr(sys,"argv",["compare_results.py","--strict","--output",str(tmp_path/"empty.json")])
    with pytest.raises(SystemExit):compare.main()
    assert (tmp_path/"empty.json").is_file()
