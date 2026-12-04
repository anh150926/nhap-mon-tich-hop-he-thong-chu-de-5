"""Mock Notification service (TV3 / NOT01), listening on port 8004."""
from __future__ import annotations

import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from services.notification.repository import (
    EventConflictError,
    create_or_get_notification,
    initialize_database,
    list_records,
)
from services.notification.schemas import (
    NotificationCreateRequest,
    NotificationListResponse,
    NotificationResponse,
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _default_db_path() -> str:
    configured = os.environ.get("NOTIFICATION_DB_PATH")
    if configured:
        return configured
    runtime_dir = os.environ.get("DEMO_DATA_DIR") or os.environ.get("RUNTIME_DIR")
    base_dir = Path(runtime_dir) if runtime_dir else PROJECT_ROOT / "runtime" / "default"
    return str(base_dir / "notification.db")


def create_app(db_path: str | None = None) -> FastAPI:
    resolved_db_path = db_path or _default_db_path()
    @asynccontextmanager
    async def lifespan(_: FastAPI):
        initialize_database(resolved_db_path)
        yield

    app = FastAPI(title="Notification Service", version="0.1.0", lifespan=lifespan)

    @app.exception_handler(RequestValidationError)
    async def validation_error_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
        details = "; ".join(
            f"{'.'.join(str(part) for part in error.get('loc', []))}: {error.get('msg', '')}"
            for error in exc.errors()
        )
        return JSONResponse(status_code=422, content={"error": {"code": "VALIDATION_ERROR", "message": details}})

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok", "service": "notification"}

    @app.post("/notify", response_model=NotificationResponse)
    def notify(payload: NotificationCreateRequest) -> JSONResponse:
        try:
            record, created = create_or_get_notification(
                resolved_db_path,
                event_id=payload.event_id,
                registration_id=payload.registration_id,
                recipient=payload.recipient,
                channel=payload.channel,
                content=payload.content,
            )
        except EventConflictError as exc:
            return JSONResponse(
                status_code=409,
                content={"error": {"code": "EVENT_CONFLICT", "message": str(exc), "event_id": payload.event_id,
                                   "registration_id": payload.registration_id}},
            )
        return JSONResponse(status_code=201 if created else 200, content=record)

    @app.get("/notifications", response_model=NotificationListResponse)
    def notifications(
        event_id: str | None = Query(default=None),
        registration_id: str | None = Query(default=None),
    ) -> dict[str, object]:
        return {"items": list_records(resolved_db_path, event_id, registration_id)}

    return app


app = create_app()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(create_app(), host="127.0.0.1", port=int(os.environ.get("NOTIFICATION_PORT", "8004")))
