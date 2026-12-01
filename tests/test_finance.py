"""Kiểm thử đơn vị và API độc lập cho Finance Service — TV3; FIN01."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest
from fastapi.routing import APIRoute
from pydantic import ValidationError

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from services.finance.app import create_app
from services.finance.billing import PriceNotFoundError, calculate_amount, find_unit_price
from services.finance.repository import list_records
from services.finance.schemas import InvoiceCreateRequest


def _get_route(app: object, path: str, method: str) -> APIRoute:
    for route in app.routes:  # type: ignore[attr-defined]
        if isinstance(route, APIRoute) and route.path == path and method in route.methods:
            return route
    raise AssertionError(f"Không tìm thấy route {method} {path}")


def test_billing_calculate_amount_and_lookup() -> None:
    assert calculate_amount(3, 500000) == 1500000
    assert isinstance(calculate_amount(4, 550000), int)
    assert find_unit_price("THHT01", "2026-1") == 500000
    assert find_unit_price("THHT03", "2026-1") == 550000

    with pytest.raises(PriceNotFoundError):
        find_unit_price("THHT01", "2099-9")

    with pytest.raises(ValueError):
        calculate_amount(0, 500000)
    with pytest.raises(ValueError):
        calculate_amount(True, 500000)  # type: ignore[arg-type]


def test_schema_rejects_amount_and_invalid_inputs() -> None:
    # Không nhận amount do Hub/client tự tính
    with pytest.raises(ValidationError):
        InvoiceCreateRequest(
            event_id="evt-amount",
            registration_id="reg-amount",
            payer_id="SV001",
            course_ref="THHT01",
            credits=3,
            semester="2026-1",
            amount=999999,  # type: ignore[call-arg]
        )

    # credits <= 0 hoặc kiểu bool/str đều bị từ chối
    with pytest.raises(ValidationError):
        InvoiceCreateRequest(
            event_id="evt-bad",
            registration_id="reg-bad",
            payer_id="SV001",
            course_ref="THHT01",
            credits=0,
            semester="2026-1",
        )


def test_health_endpoint(tmp_path: Path) -> None:
    app = create_app(db_path=str(tmp_path / "finance.db"))
    health_route = _get_route(app, "/health", "GET")
    body = health_route.endpoint()
    assert body == {"status": "ok", "service": "finance"}


def test_create_invoice_and_idempotency(tmp_path: Path) -> None:
    db_path = str(tmp_path / "finance.db")
    app = create_app(db_path=db_path)
    post_route = _get_route(app, "/invoices", "POST")
    get_route = _get_route(app, "/invoices", "GET")

    req = InvoiceCreateRequest(
        event_id="b8d781a7-1000-4000-8000-000000000001",
        registration_id="b8d781a7-2000-4000-8000-000000000001",
        payer_id="SV001",
        course_ref="THHT01",
        credits=3,
        semester="2026-1",
    )

    resp1 = post_route.endpoint(req)
    body1 = json.loads(resp1.body.decode("utf-8"))
    assert resp1.status_code == 201
    assert body1["unit_price"] == 500000
    assert body1["amount"] == 1500000
    assert body1["currency"] == "VND"
    assert body1["status"] == "CREATED"
    assert isinstance(body1["invoice_id"], str)

    # Gửi lặp cùng event_id và cùng nội dung nghiệp vụ -> 200 và trả bản ghi cũ
    resp2 = post_route.endpoint(req)
    body2 = json.loads(resp2.body.decode("utf-8"))
    assert resp2.status_code == 200
    assert body2["invoice_id"] == body1["invoice_id"]
    assert len(list_records(db_path)) == 1

    # Kiểm tra GET /invoices lọc theo event_id
    get_body = get_route.endpoint(event_id=req.event_id, registration_id=None)
    assert len(get_body["items"]) == 1
    assert get_body["items"][0]["invoice_id"] == body1["invoice_id"]


def test_invoice_conflicts_return_409(tmp_path: Path) -> None:
    db_path = str(tmp_path / "finance.db")
    app = create_app(db_path=db_path)
    post_route = _get_route(app, "/invoices", "POST")

    base_req = InvoiceCreateRequest(
        event_id="evt-001",
        registration_id="reg-001",
        payer_id="SV003",
        course_ref="THHT03",
        credits=4,
        semester="2026-1",
    )
    resp1 = post_route.endpoint(base_req)
    assert resp1.status_code == 201

    # Cùng event_id nhưng khác payload nghiệp vụ -> 409 EVENT_CONFLICT
    conflict_req = InvoiceCreateRequest(
        event_id="evt-001",
        registration_id="reg-001",
        payer_id="SV003",
        course_ref="THHT03",
        credits=3,
        semester="2026-1",
    )
    resp_evt = post_route.endpoint(conflict_req)
    body_evt = json.loads(resp_evt.body.decode("utf-8"))
    assert resp_evt.status_code == 409
    assert body_evt["error"]["code"] == "EVENT_CONFLICT"

    # Khác event_id nhưng trùng registration_id -> 409 EVENT_CONFLICT
    conflict_reg = InvoiceCreateRequest(
        event_id="evt-002",
        registration_id="reg-001",
        payer_id="SV003",
        course_ref="THHT03",
        credits=4,
        semester="2026-1",
    )
    resp_reg = post_route.endpoint(conflict_reg)
    body_reg = json.loads(resp_reg.body.decode("utf-8"))
    assert resp_reg.status_code == 409
    assert body_reg["error"]["code"] == "EVENT_CONFLICT"
    assert len(list_records(db_path)) == 1


def test_price_not_found_returns_422(tmp_path: Path) -> None:
    db_path = str(tmp_path / "finance.db")
    app = create_app(db_path=db_path)
    post_route = _get_route(app, "/invoices", "POST")

    # TC-FIN-PRICE-01: không có đơn giá -> 422 PRICE_NOT_FOUND
    missing_price_req = InvoiceCreateRequest(
        event_id="b8d781a7-1000-4000-8000-000000000099",
        registration_id="b8d781a7-2000-4000-8000-000000000099",
        payer_id="SV001",
        course_ref="THHT01",
        credits=3,
        semester="2099-9",
    )
    resp_p = post_route.endpoint(missing_price_req)
    body_p = json.loads(resp_p.body.decode("utf-8"))
    assert resp_p.status_code == 422
    assert body_p["error"]["code"] == "PRICE_NOT_FOUND"
    assert len(list_records(db_path)) == 0
