"""Finance Service, cổng 8003.
Endpoint: POST /invoices; GET /invoices; GET /health.

Chủ trì: TV3. Mã việc: FIN01.
"""
from __future__ import annotations

import os
from pathlib import Path

from fastapi import FastAPI, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from services.finance.billing import (
    DEFAULT_SEED_PATH,
    PriceNotFoundError,
    calculate_amount,
    find_unit_price,
)
from services.finance.repository import (
    EventConflictError,
    create_or_get_invoice,
    initialize_database,
    list_records,
)
from services.finance.schemas import InvoiceCreateRequest, InvoiceListResponse, InvoiceResponse


PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _default_db_path() -> str:
    env_path = os.environ.get("FINANCE_DB_PATH")
    if env_path:
        return env_path
    arch = os.environ.get("ARCH", "").strip().lower()
    notif = os.environ.get("ENABLE_NOTIFICATION", "").strip()
    if arch in {"p2p", "hub"}:
        suffix = "4app" if notif == "1" else "3app"
        config_dir = f"{arch}_{suffix}"
    else:
        config_dir = "default"
    runtime_dir = os.environ.get("DEMO_DATA_DIR") or os.environ.get("RUNTIME_DIR")
    base_dir = Path(runtime_dir) if runtime_dir else PROJECT_ROOT / "runtime" / config_dir
    return str(base_dir / "finance.db")


def _error_payload(
    code: str,
    message: str,
    event_id: str | None = None,
    registration_id: str | None = None,
) -> dict[str, object]:
    error_body: dict[str, object] = {"code": code, "message": message}
    if event_id:
        error_body["event_id"] = event_id
    if registration_id:
        error_body["registration_id"] = registration_id
    return {"error": error_body}


def create_app(
    db_path: str | None = None,
    seed_path: str | Path | None = None,
) -> FastAPI:
    """Khởi tạo FastAPI và khai báo các endpoint Finance theo contract."""
    resolved_db_path = str(db_path) if db_path is not None else _default_db_path()
    configured_seed = os.environ.get("SEED_FILE")
    resolved_seed_path = (
        Path(seed_path) if seed_path is not None
        else Path(configured_seed) if configured_seed
        else DEFAULT_SEED_PATH
    )

    initialize_database(resolved_db_path)

    app = FastAPI(title="Finance Service", version="0.1.0")

    @app.exception_handler(RequestValidationError)
    async def _validation_exception_handler(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        body = exc.body if isinstance(exc.body, dict) else {}
        event_id = body.get("event_id") if isinstance(body.get("event_id"), str) else None
        registration_id = (
            body.get("registration_id") if isinstance(body.get("registration_id"), str) else None
        )
        details = "; ".join(
            f"{'.'.join(str(part) for part in err.get('loc', []))}: {err.get('msg', '')}"
            for err in exc.errors()
        )
        return JSONResponse(
            status_code=422,
            content=_error_payload(
                "VALIDATION_ERROR",
                details or "Dữ liệu đầu vào không hợp lệ.",
                event_id=event_id,
                registration_id=registration_id,
            ),
        )

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok", "service": "finance"}

    @app.post("/invoices", response_model=InvoiceResponse)
    def create_invoice(payload: InvoiceCreateRequest) -> JSONResponse:
        try:
            unit_price = find_unit_price(
                payload.course_ref,
                payload.semester,
                seed_path=resolved_seed_path,
            )
        except PriceNotFoundError as exc:
            return JSONResponse(
                status_code=422,
                content=_error_payload(
                    "PRICE_NOT_FOUND",
                    str(exc),
                    event_id=payload.event_id,
                    registration_id=payload.registration_id,
                ),
            )

        amount = calculate_amount(payload.credits, unit_price)

        try:
            record, created = create_or_get_invoice(
                resolved_db_path,
                event_id=payload.event_id,
                registration_id=payload.registration_id,
                payer_id=payload.payer_id,
                course_ref=payload.course_ref,
                credits=payload.credits,
                semester=payload.semester,
                unit_price=unit_price,
                amount=amount,
            )
        except EventConflictError as exc:
            return JSONResponse(
                status_code=409,
                content=_error_payload(
                    "EVENT_CONFLICT",
                    str(exc),
                    event_id=payload.event_id,
                    registration_id=payload.registration_id,
                ),
            )

        return JSONResponse(status_code=201 if created else 200, content=record)

    @app.get("/invoices", response_model=InvoiceListResponse)
    def get_invoices(
        event_id: str | None = Query(default=None),
        registration_id: str | None = Query(default=None),
    ) -> dict[str, object]:
        items = list_records(
            resolved_db_path,
            event_id=event_id,
            registration_id=registration_id,
        )
        return {"items": items}

    return app


if __name__ == "__main__":
    import uvicorn

    port = int(os.environ.get("FINANCE_PORT", "8003"))
    uvicorn.run(create_app(), host="127.0.0.1", port=port)
