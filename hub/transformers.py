"""Baseline có hai mapper LMS/Finance. Chỉ thêm mapper Notification sau khi E2EH đã lưu baseline. Không tính amount ở đây.

Chủ trì: TV2. Mã việc: MAP01, EXTH.
Khung chưa triển khai; đối chiếu docs/API_CONTRACT.md trước khi cài đặt.
"""


def map_lms_payload(event: dict[str, object]) -> dict[str, object]:
    """Ánh xạ canonical event sang schema LMS"""
    raise NotImplementedError("TV2/MAP01: Ánh xạ canonical event sang schema LMS chưa được cài đặt.")


def map_finance_payload(event: dict[str, object]) -> dict[str, object]:
    """Ánh xạ event sang schema Finance, giữ credits và không tính tiền"""
    raise NotImplementedError("TV2/MAP01: Ánh xạ event sang schema Finance, giữ credits và không tính tiền chưa được cài đặt.")
