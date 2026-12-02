"""Mock Notification API: POST /notify, GET /notifications, GET /health."""
from __future__ import annotations

import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from services.notification.repository import (
    EventConflictError,
    create_or_get_notification,
    get_default_db_path,
    initialize_database,
    list_records,
)
from services.notification.schemas import (
    NotificationCreateRequest,
    NotificationListResponse,
    NotificationResponse,
)


def create_app(db_path: str | None = None) -> FastAPI:
    resolved_db_path = db_path or get_default_db_path()

    @asynccontextmanager
    async def lifespan(_: FastAPI):
        initialize_database(resolved_db_path)
        yield

    app = FastAPI(title="Notification Service", version="1.0.0", lifespan=lifespan)

    @app.exception_handler(RequestValidationError)
    async def validation_error(_: Request, exc: RequestValidationError) -> JSONResponse:
        return JSONResponse(
            status_code=422,
            content={"error": {"code": "VALIDATION_ERROR", "message": str(exc)}},
        )

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok", "service": "notification"}

    @app.post("/notify", response_model=NotificationResponse)
    def notify(payload: NotificationCreateRequest) -> JSONResponse:
        try:
            record, created = create_or_get_notification(
                resolved_db_path, payload.model_dump()
            )
        except EventConflictError as exc:
            return JSONResponse(
                status_code=409,
                content={"error": {
                    "code": "EVENT_CONFLICT",
                    "message": str(exc),
                    "event_id": payload.event_id,
                    "registration_id": payload.registration_id,
                }},
            )
        return JSONResponse(status_code=201 if created else 200, content=record)

    @app.get("/notifications", response_model=NotificationListResponse)
    def notifications(
        event_id: str | None = Query(default=None),
        registration_id: str | None = Query(default=None),
    ) -> dict[str, list[dict[str, object]]]:
        return {"items": list_records(resolved_db_path, event_id, registration_id)}

    return app


app = create_app()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=int(os.getenv("NOTIFICATION_PORT", "8004")))
