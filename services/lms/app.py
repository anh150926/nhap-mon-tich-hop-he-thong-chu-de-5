"""LMS Service, cổng 8002.
Endpoint: POST /enrollments; GET /enrollments; GET /health.

Chủ trì: TV2. Mã việc: LMS01.
"""

from contextlib import asynccontextmanager
from typing import Optional

from fastapi import FastAPI, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from services.lms.repository import (
    create_or_get_enrollment,
    get_default_db_path,
    initialize_database,
    list_records,
)
from services.lms.schemas import EnrollmentRequest


def create_app(db_path: Optional[str] = None) -> FastAPI:
    """Khởi tạo FastAPI và khai báo các endpoint theo contract."""

    def resolve_db_path() -> str:
        return db_path or get_default_db_path()

    @asynccontextmanager
    async def lifespan(_: FastAPI):
        initialize_database(resolve_db_path())
        yield

    lms_app = FastAPI(title="LMS Service", version="1.0.0", lifespan=lifespan)

    @lms_app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=422,
            content={
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": "Dữ liệu đầu vào không hợp lệ hoặc thiếu trường bắt buộc.",
                }
            },
        )

    @lms_app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok", "service": "lms"}

    @lms_app.post("/enrollments")
    def create_enrollment(payload: EnrollmentRequest) -> JSONResponse:
        outcome, result = create_or_get_enrollment(
            resolve_db_path(), payload.model_dump()
        )
        if outcome == "created":
            return JSONResponse(status_code=201, content=result)
        if outcome == "duplicate":
            return JSONResponse(status_code=200, content=result)

        return JSONResponse(
            status_code=409,
            content={
                "error": {
                    "code": "EVENT_CONFLICT",
                    "message": result["message"],
                },
                "event_id": payload.event_id,
                "registration_id": payload.registration_id,
            },
        )

    @lms_app.get("/enrollments")
    def get_enrollments(
        registration_id: Optional[str] = Query(default=None),
        event_id: Optional[str] = Query(default=None),
    ) -> dict[str, list]:
        items = list_records(
            resolve_db_path(),
            event_id=event_id,
            registration_id=registration_id,
        )
        return {"items": items}

    return lms_app


app = create_app()