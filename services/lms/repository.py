"""SQLite riêng; DB sinh dưới runtime/<cấu_hình>/, không commit.
Chống lặp theo event_id và registration_id; cùng ID khác payload trả xung đột.

Chủ trì: TV2. Mã việc: LMS01.
Khung chưa triển khai; đối chiếu docs/API_CONTRACT.md trước khi cài đặt.
"""


def initialize_database(db_path: str) -> None:
    """Tạo schema/ràng buộc SQLite riêng"""
    raise NotImplementedError("TV2/LMS01: Tạo schema/ràng buộc SQLite riêng chưa được cài đặt.")


def list_records(db_path: str, event_id: str | None = None) -> list[dict[str, object]]:
    """Tra cứu bản ghi để đối soát qua API"""
    raise NotImplementedError("TV2/LMS01: Tra cứu bản ghi để đối soát qua API chưa được cài đặt.")
