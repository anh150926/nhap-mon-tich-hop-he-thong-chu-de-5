"""Academic API on port 8001 (ACA01); store PENDING before dispatch."""
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Callable

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from common.config import load_settings
from common.logger import get_logger
from services.academic import repository
from services.academic.schemas import RegistrationRequest


def create_app(
    db_path: str | Path | None = None,
    seed_file: str | Path | None = None,
    settings: dict[str, object] | None = None,
    dispatcher: Callable[[dict], dict] | None = None,
) -> FastAPI:
    """Dependencies can be injected for isolated unit tests, never for demo evidence."""
    config = load_settings() if settings is None else dict(settings)
    database = db_path if db_path is not None else config["academic_db_path"]
    seed = seed_file if seed_file is not None else config["seed_file"]
    if config["arch"] == "P2P" and config["enable_notification"]:
        raise ValueError("P2P Notification must be implemented after the E2EP baseline (EXTP)")

    @asynccontextmanager
    async def lifespan(_: FastAPI):
        repository.initialize_database(database)
        repository.seed_catalog(database, seed, config["academic_semesters"])
        yield

    app = FastAPI(title="Academic Service", version="1.0.0", lifespan=lifespan)

    @app.exception_handler(RequestValidationError)
    async def invalid_request(_, exc: RequestValidationError):
        return JSONResponse(status_code=422, content={"error": {
            "code": "VALIDATION_ERROR", "message": "Cần student_id, course_code, semester hợp lệ; không nhận tín chỉ/giá từ client."}})

    @app.get("/health")
    def health():
        return {"status": "ok", "service": "academic", "arch": config["arch"]}

    @app.get("/registrations")
    def registrations(event_id: str | None = None, registration_id: str | None = None):
        return {"items": repository.list_records(database, event_id=event_id, registration_id=registration_id)}

    @app.post("/registrations")
    def register(request: RegistrationRequest):
        try:
            record = repository.create_registration(database, request.model_dump())
        except repository.InvalidRegistration as exc:
            return JSONResponse(status_code=422, content={"error": {"code": "VALIDATION_ERROR", "message": str(exc)}})
        except repository.RegistrationExists as exc:
            return JSONResponse(status_code=409, content={
                "error": {"code": "REGISTRATION_EXISTS", "message": "Đăng ký đã tồn tại; không gửi tích hợp lần nữa."},
                "registration_id": exc.record["registration_id"], "event_id": exc.record["event_id"],
            })
        event = record["event"]
        try:
            if dispatcher is not None:
                result = dispatcher(event)
            elif config["arch"] == "HUB":
                from services.academic import hub_client
                result = hub_client.send_registration_event(event, config)
            else:
                from services.academic import p2p_client
                result = p2p_client.dispatch_registration(event, config)
        except Exception:
            # Keep the saved registration visible even if a local adapter crashes.
            get_logger("academic").exception("dispatch_error", extra={"event_id": event["event_id"]})
            result = dict(integration_status="FAILED", deliveries=[dict(
                target="academic", status="FAILED", http_status=None, error="DISPATCH_ERROR", duration_ms=0)])
        repository.save_delivery_result(database, event["registration_id"], result)
        status = result["integration_status"]
        code = result.get("http_status", {"SUCCESS": 201, "PARTIAL": 200, "FAILED": 502}[status])
        return JSONResponse(status_code=code, content=dict(
            event_id=event["event_id"], registration_id=event["registration_id"],
            integration_status=status, deliveries=result["deliveries"]))

    return app


app = create_app()
