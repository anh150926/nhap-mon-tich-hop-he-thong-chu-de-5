"""SQLite riêng; DB sinh dưới runtime/<cấu_hình>/, không commit.
Khóa nghiệp vụ unique(student_id, course_code, semester); lưu trạng thái tích hợp và kết quả từng đích.

Chủ trì: TV1. Mã việc: ACA01.
Khung chưa triển khai; đối chiếu docs/API_CONTRACT.md trước khi cài đặt.
"""


def initialize_database(db_path: str) -> None:
    """Tạo schema/ràng buộc SQLite riêng"""
    raise NotImplementedError("TV1/ACA01: Tạo schema/ràng buộc SQLite riêng chưa được cài đặt.")


def list_records(db_path: str, event_id: str | None = None) -> list[dict[str, object]]:
    """Tra cứu bản ghi để đối soát qua API"""
    raise NotImplementedError("TV1/ACA01: Tra cứu bản ghi để đối soát qua API chưa được cài đặt.")
