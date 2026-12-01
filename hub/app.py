"""Cổng 8000: POST /events/register, GET /logs, GET /health.

Chủ trì: TV2. Mã việc: HUB01.
"""

from typing import Any, Optional

from fastapi import FastAPI, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, field_validator

from hub.router import get_delivery_logs, route_registration_event


class EventPayload(BaseModel):
    student_id: str
    student_name: str
    course_code: str
    credits: int
    semester: str
    notification_recipient: str

    @field_validator(
        "student_id",
        "student_name",
        "course_code",
        "semester",
        "notification_recipient",
        mode="before",
    )
    @classmethod
    def must_not_be_blank(cls, v: Any) -> str:
        if not isinstance(v, str) or not v.strip():
            raise ValueError("Trường chuỗi bắt buộc không được để trống")
        return v.strip()

    @field_validator("credits", mode="before")
    @classmethod
    def must_be_strict_positive_int(cls, v: Any) -> int:
        if isinstance(v, bool) or not isinstance(v, int) or v <= 0:
            raise ValueError("credits phải là số nguyên dương (từ chối bool, chuỗi, số thực)")
        return v


class CourseRegisteredEvent(BaseModel):
    event_id: str
    event_type: str
    registration_id: str
    occurred_at: str
    payload: EventPayload

    @field_validator("event_id", "event_type", "registration_id", "occurred_at", mode="before")
    @classmethod
    def must_not_be_blank(cls, v: Any) -> str:
        if not isinstance(v, str) or not v.strip():
            raise ValueError("Trường chuỗi bắt buộc không được để trống")
        return v.strip()


def create_app() -> FastAPI:
    """Tạo API Hub và ghép router/logger."""
    hub_app = FastAPI(title="Integration Hub Service", version="1.0.0")

    @hub_app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=422,
            content={
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": "Sự kiện gửi lên Hub không hợp lệ hoặc thiếu trường bắt buộc.",
                }
            },
        )

    @hub_app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok", "service": "hub"}

    @hub_app.post("/events/register")
    def receive_register_event(event: CourseRegisteredEvent) -> JSONResponse:
        if event.event_type != "COURSE_REGISTERED":
            return JSONResponse(
                status_code=422,
                content={
                    "error": {
                        "code": "VALIDATION_ERROR",
                        "message": f"event_type không được hỗ trợ: {event.event_type}",
                    },
                    "event_id": event.event_id,
                    "registration_id": event.registration_id,
                },
            )

        try:
            result = route_registration_event(event.model_dump())
        except ValueError as exc:
            return JSONResponse(
                status_code=500,
                content={
                    "error": {
                        "code": "HUB_CONFIG_ERROR",
                        "message": str(exc),
                    },
                    "event_id": event.event_id,
                    "registration_id": event.registration_id,
                },
            )

        status_code = 502 if result["integration_status"] == "FAILED" else 200
        return JSONResponse(status_code=status_code, content=result)

    @hub_app.get("/logs")
    def get_logs(event_id: Optional[str] = Query(default=None)) -> dict[str, list]:
        return {"items": get_delivery_logs(event_id=event_id)}

    return hub_app


app = create_app()