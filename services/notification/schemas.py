"""Request and response models for the mock Notification service (TV3 / NOT01)."""
from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field, StrictStr, field_validator


class NotificationCreateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    event_id: StrictStr = Field(..., min_length=1)
    registration_id: StrictStr = Field(..., min_length=1)
    recipient: StrictStr = Field(..., min_length=1)
    channel: StrictStr
    content: StrictStr = Field(..., min_length=1)

    @field_validator("event_id", "registration_id", "recipient", "channel", "content")
    @classmethod
    def strip_and_reject_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Trường dữ liệu không được để trống.")
        return value

    @field_validator("channel")
    @classmethod
    def require_mock_channel(cls, value: str) -> str:
        if value != "mock":
            raise ValueError("channel chỉ hỗ trợ giá trị 'mock'.")
        return value


class NotificationResponse(BaseModel):
    notification_id: str
    event_id: str
    registration_id: str
    recipient: str
    channel: str
    content: str
    status: str
    created_at: str


class NotificationListResponse(BaseModel):
    items: list[NotificationResponse]
