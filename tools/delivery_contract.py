"""Shared evidence contract for TV1 verification and unpacked-package checks."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import xml.etree.ElementTree as ET

REQUIRED_SUITE_CASES = {
    "test_e2e_p2p": {*[f"test_p2p_three_real_apps_and_invoice[{n}]" for n in range(3)], "test_p2p_invalid_and_duplicate_do_not_dispatch",
                     "test_p2p_persisted_results_survive_service_restart", "test_p2p_missing_price_keeps_lms_and_saved_registration"},
    "test_e2e_hub": {*[f"test_hub_three_real_apps_and_invoice_and_logs[{n}]" for n in range(3)], "test_hub_invalid_and_duplicate_do_not_dispatch",
                     "test_hub_persisted_results_and_logs_survive_restart", "test_hub_missing_price_returns_partial_and_logs_both_targets"},
    "test_e2e_p2p_extension": {"test_notification_extension_four_real_services",
                               "test_finance_down_still_delivers_lms_notification_and_no_auto_replay",
                               "test_other_target_down_does_not_suppress_remaining_deliveries[lms]",
                               "test_other_target_down_does_not_suppress_remaining_deliveries[notification]"},
    "test_e2e_smoke": {"test_demo_profile_health_smoke"},
    "test_e2e_hub_exth": {"test_tc04_hub_4app_extension"},
}
HTTP_PROFILES = {"p2p_3app": "p2p_3app", "hub_3app": "hub_3app", "p2p_4app": "p2p_4app",
                 "p2p_finance_down": "p2p_4app", "hub_baseline_down": "hub_3app", "hub_baseline_lms_down": "hub_3app",
                 "hub_4app": "hub_4app"}
REQUIRED_HTTP_CASES = set(HTTP_PROFILES)


def source_hashes(root: Path) -> dict[str, str]:
    files = [root / "requirements.txt", root / ".env.example"]
    for directory in ("common", "services", "hub", "scripts", "tests", "tools", "data", "postman"):
        files += [p for p in (root / directory).rglob("*") if p.is_file() and p.suffix in (".py", ".json")]
    return {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in files}


def validate_suite_report(path: Path) -> dict:
    cases = list(ET.parse(path).iter("testcase"))
    if not cases or any(c.find(tag) is not None for c in cases for tag in ("failure", "error", "skipped")):
        raise ValueError("Suite must contain passing tests with no failure/error/skip")
    observed = {}
    for case in cases:
        module = next((p for p in case.get("classname", "").split(".") if p.startswith("test_")), "")
        observed.setdefault(module, set()).add(case.get("name", ""))
    missing = [f"{module}::{name}" for module, names in REQUIRED_SUITE_CASES.items()
               for name in names if name not in observed.get(module, set())]
    if missing:
        raise ValueError("Missing required suite cases: " + ", ".join(sorted(missing)))
    return {"passed": len(cases), "failed": 0, "skipped": 0, "required_cases_present": True}


def validate_delivery_evidence(project: Path, output: Path) -> dict:
    """Reconcile child summary against JUnit, seven receipts and actual source."""
    report = json.loads((output / "run.json").read_text(encoding="utf-8"))
    if report.get("status") != "technical_checks_passed" or report.get("source_unchanged_during_run") is not True:
        raise ValueError("Delivery summary does not confirm a complete unchanged-source run")
    suite = validate_suite_report(output / "full_suite.xml")
    if report.get("hub_4app_tested") is not True:
        raise ValueError("Delivery summary does not confirm Hub four-app verification")
    claimed = report.get("pytest", {})
    if any(claimed.get(key) != value for key, value in suite.items()):
        raise ValueError("Delivery summary differs from JUnit")
    cases = report.get("http_cases")
    if not isinstance(cases, list) or len(cases) != len(REQUIRED_HTTP_CASES):
        raise ValueError("Missing or duplicate required HTTP cases")
    names = [case.get("case") for case in cases if isinstance(case, dict)]
    if len(names) != len(cases) or set(names) != REQUIRED_HTTP_CASES:
        raise ValueError("Missing or duplicate required HTTP cases")
    for case in cases:
        name = case["case"]
        receipt = json.loads((output / "http_cases" / name / "case.json").read_text(encoding="utf-8"))
        for record in (case, receipt):
            cleanup = record.get("cleanup", {})
            if (record.get("status") != "passed" or record.get("error") is not None
                    or record.get("profile") != HTTP_PROFILES[name]
                    or cleanup.get("processes_exited") is not True or cleanup.get("errors") != []):
                raise ValueError(f"HTTP case did not confirm success and cleanup: {name}")
        if receipt.get("ports_closed") is not True:
            raise ValueError(f"HTTP case ports not confirmed closed: {name}")
    actual = source_hashes(project)
    if not actual or report.get("source_sha256") != actual:
        raise ValueError("Delivery source hashes differ from extracted source")
    return {"pytest": suite, "http_cases": len(cases), "hub_4app_tested": True,
            "source_unchanged_during_checks": True}
