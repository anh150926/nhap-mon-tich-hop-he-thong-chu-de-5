"""Module lưu/đọc hub_logs.db; interface để TV2 gọi. Không đọc trực tiếp DB các ứng dụng đích.

Chủ trì: TV3. Mã việc: LOG01.
Khung chưa triển khai; đối chiếu docs/API_CONTRACT.md trước khi cài đặt.
"""


def record_delivery(event_id: str, target: str, status: str, http_status: int | None, error: str | None, duration_ms: float) -> None:
    """Lưu từng kết quả chuyển tiếp và timestamp"""
    raise NotImplementedError("TV3/LOG01: Lưu từng kết quả chuyển tiếp và timestamp chưa được cài đặt.")


def list_deliveries(event_id: str | None = None) -> list[dict[str, object]]:
    """Tra cứu log Hub theo event_id"""
    raise NotImplementedError("TV3/LOG01: Tra cứu log Hub theo event_id chưa được cài đặt.")
