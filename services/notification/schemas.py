"""Request and response models for the mock Notification service (NOT01)."""
from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field, field_validator


class NotificationCreateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    event_id: str = Field(..., min_length=1)
    registration_id: str = Field(..., min_length=1)
    recipient: str = Field(..., min_length=1)
    channel: str = "mock"
    content: str = Field(..., min_length=1)

    @field_validator("event_id", "registration_id", "recipient", "channel", "content")
    @classmethod
    def strip_and_require_non_empty(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Field must not be empty")
        return value

    @field_validator("channel")
    @classmethod
    def only_mock_channel(cls, value: str) -> str:
        if value != "mock":
            raise ValueError("Only the mock channel is supported")
        return value


class NotificationResponse(BaseModel):
    notification_id: str
    event_id: str
    registration_id: str
    recipient: str
    channel: str
    content: str
    status: str


class NotificationListResponse(BaseModel):
    items: list[NotificationResponse]
