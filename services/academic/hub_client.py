"""Client chỉ gửi canonical event đến Hub, không đọc URL/schema các đích.

Chủ trì: TV1. Mã việc: CLI01.
Khung chưa triển khai; đối chiếu docs/API_CONTRACT.md trước khi cài đặt.
"""


def send_registration_event(event: dict[str, object]) -> dict[str, object]:
    """Gửi một sự kiện tới Hub với ngân sách timeout phù hợp"""
    raise NotImplementedError("TV1/CLI01: Gửi một sự kiện tới Hub với ngân sách timeout phù hợp chưa được cài đặt.")
