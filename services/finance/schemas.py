"""DTO/validation riêng của ứng dụng Finance.
Trường cần định nghĩa: event_id, registration_id, payer_id, course_ref, credits, semester.
Không nhận amount do Hub hoặc bên gọi tính.

Chủ trì: TV3. Mã việc: FIN01.
"""
from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field, StrictInt, field_validator


class InvoiceCreateRequest(BaseModel):
    """Payload tạo hóa đơn gửi tới POST /invoices."""

    model_config = ConfigDict(extra="forbid")

    event_id: str = Field(..., min_length=1)
    registration_id: str = Field(..., min_length=1)
    payer_id: str = Field(..., min_length=1)
    course_ref: str = Field(..., min_length=1)
    credits: StrictInt = Field(..., gt=0)
    semester: str = Field(..., min_length=1)

    @field_validator("event_id", "registration_id", "payer_id", "course_ref", "semester")
    @classmethod
    def _strip_and_require_non_empty(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Trường dữ liệu không được để trống.")
        return cleaned


class InvoiceResponse(BaseModel):
    """Phản hồi chuẩn khi tạo mới hoặc trả lại hóa đơn đã tồn tại."""

    invoice_id: str
    event_id: str
    registration_id: str
    payer_id: str
    course_ref: str
    credits: int
    semester: str
    unit_price: int
    amount: int
    currency: str
    status: str
    created_at: str


class InvoiceListResponse(BaseModel):
    """Phản hồi danh sách hóa đơn cho GET /invoices."""

    items: list[InvoiceResponse]
