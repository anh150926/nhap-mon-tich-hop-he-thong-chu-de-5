"""DTO/validation riêng của ứng dụng LMS.
Trường định nghĩa: event_id, registration_id, learner_code, class_id, full_name, semester.

Chủ trì: TV2. Mã việc: LMS01.
"""

from pydantic import BaseModel, field_validator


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
            raise ValueError("Trường bắt buộc không được để trống")
        return v.strip()


class EnrollmentResponse(BaseModel):
    enrollment_id: str
    event_id: str
    registration_id: str
    learner_code: str
    class_id: str
    full_name: str
    semester: str
    status: str