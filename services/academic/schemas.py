"""Academic owns its request and canonical-event schemas (ACA01)."""
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

RequiredText = Annotated[str, StringConstraints(strict=True, strip_whitespace=True, min_length=1)]


class RegistrationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    student_id: RequiredText
    course_code: RequiredText
    semester: RequiredText


class EventPayload(BaseModel):
    model_config = ConfigDict(extra="forbid")
    student_id: RequiredText
    student_name: RequiredText
    course_code: RequiredText
    credits: int = Field(strict=True, gt=0)
    semester: RequiredText
    notification_recipient: RequiredText


class CourseRegisteredEvent(BaseModel):
    event_id: RequiredText
    event_type: Literal["COURSE_REGISTERED"] = "COURSE_REGISTERED"
    registration_id: RequiredText
    occurred_at: RequiredText
    payload: EventPayload
