# TC-08 — DUP01 nhận lặp và xung đột ID

**Trạng thái:** Đã chạy kiểm chứng API trong tiến trình bằng FastAPI `TestClient` ngày 02/12/2026 (UTC). Đây là kiểm tra HTTP route với SQLite tạm riêng từng dịch vụ; chưa phải smoke test qua cụm nhiều process/port.

- **Môi trường:** Python 3.12; dependencies hiện có trong workspace.
- **Người chạy/reviewer:** chạy bằng agent hỗ trợ; reviewer TV2 chưa ghi nhận.
- **Dữ liệu:** payload giả lập cho LMS, Finance, Notification; mỗi DB bắt đầu rỗng và được tạo dưới thư mục temporary độc lập.
- **Các bước:** tạo mới; POST lại cùng event/payload; POST cùng event nhưng đổi dữ liệu; POST event khác nhưng dùng lại registration ID; GET danh sách sau từng nhóm.
- **Kết quả mong đợi:** `201`, `200` trả lại nguyên bản ghi, hai trường hợp xung đột trả `409 EVENT_CONFLICT`; record count tăng 0→1 sau tạo và giữ ở 1 sau replay/xung đột.
- **Kết quả thực tế:** cả LMS, Finance và Notification đều khớp mong đợi. Chi tiết request/response trong `lms/exchanges.json`, `finance/exchanges.json`, `notification/exchanges.json`; tổng hợp tại `run.json`.
- **Lệnh:** `python scripts/run_dup01.py`; test: `python -m pytest -q -p no:cacheprovider --basetemp=.pytest-tmp tests/test_notification.py tests/test_idempotency.py`.
- **Nhận xét/giới hạn:** chức năng idempotency của ba destination API đạt trong phạm vi này. Chưa xác nhận tích hợp Notification vào cụm 4 app hoặc chạy qua cổng mạng thật. Reviewer TV2 vẫn cần review DUP01 theo phân công.
