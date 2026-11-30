from typing import Optional
from fastapi import FastAPI, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, field_validator

from services.lms.db import create_or_get_enrollment, init_db, list_enrollments

app = FastAPI(title="LMS Service", version="1.0.0")


@app.on_event("startup")
def on_startup() -> None:
    init_db()


@app.exception_handler(RequestValidationError)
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


class EnrollmentRequest(BaseModel):
    event_id: str
    registration_id: str
    learner_code: str
    class_id: str
    full_name: str
    semester: str

    @field_validator("*")
    @classmethod
    def must_not_be_blank(cls, v: str) -> str:
        if not isinstance(v, str) or not v.strip():
            raise ValueError("Trường không được để trống")
        return v.strip()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "lms"}


@app.post("/enrollments")
def create_enrollment(payload: EnrollmentRequest) -> JSONResponse:
    outcome, result = create_or_get_enrollment(payload.model_dump())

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


@app.get("/enrollments")
def get_enrollments(
    registration_id: Optional[str] = Query(default=None),
    event_id: Optional[str] = Query(default=None),
) -> dict[str, list]:
    items = list_enrollments(registration_id=registration_id, event_id=event_id)
    return {"items": items}