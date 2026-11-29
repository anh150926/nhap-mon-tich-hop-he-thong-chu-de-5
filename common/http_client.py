"""HTTP client đồng bộ dùng chung. Timeout 2 giây/đích, 8 giây khi Academic chờ Hub; không tự retry POST.

Chủ trì: TV1. Mã việc: CFG01.
Khung chưa triển khai; đối chiếu docs/API_CONTRACT.md trước khi cài đặt.
"""


def post_json(url: str, payload: dict[str, object], timeout_seconds: float) -> dict[str, object]:
    """Gửi HTTP thật và chuẩn hóa kết quả/lỗi kết nối"""
    raise NotImplementedError("TV1/CFG01: Gửi HTTP thật và chuẩn hóa kết quả/lỗi kết nối chưa được cài đặt.")
