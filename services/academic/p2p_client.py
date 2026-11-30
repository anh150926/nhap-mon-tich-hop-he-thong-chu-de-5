"""Client kết nối trực tiếp. Baseline chỉ LMS + Finance; adapter Notification phải bổ sung sau snapshot E2EP.

Chủ trì: TV1. Mã việc: P2P01, EXTP.
Khung chưa triển khai; đối chiếu docs/API_CONTRACT.md trước khi cài đặt.
"""


def dispatch_registration(event: dict[str, object]) -> dict[str, object]:
    """Map và gửi trực tiếp tới LMS/Finance, tổng hợp kết quả từng đích"""
    raise NotImplementedError("TV1/P2P01: Map và gửi trực tiếp tới LMS/Finance, tổng hợp kết quả từng đích chưa được cài đặt.")
