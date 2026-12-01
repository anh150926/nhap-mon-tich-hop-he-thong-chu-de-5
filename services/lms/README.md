# services/lms

**Chủ trì:** TV2. **Mã việc:** `LMS01`.

- `app.py`: FastAPI trên cổng `8002` (`POST /enrollments`, `GET /enrollments`, `GET /health`).
- `schemas.py`: DTO/validation riêng (`event_id`, `registration_id`, `learner_code`, `class_id`, `full_name`, `semester`), từ chối chuỗi rỗng hoặc thiếu trường với `422 VALIDATION_ERROR`.
- `repository.py`: lưu/truy vấn SQLite riêng, bảo vệ chống trùng đồng thời nguyên tử bằng transaction `BEGIN IMMEDIATE` + xử lý `IntegrityError`, đóng kết nối SQLite rõ ràng sau mỗi thao tác.

Giữ schema độc lập; chỉ tương tác qua API, không đọc trực tiếp DB ứng dụng khác. Contract chính nằm ở [API_CONTRACT.md](../../docs/API_CONTRACT.md).

## Biến môi trường & đường dẫn DB
Thứ tự xác định tệp SQLite riêng (sinh trong `runtime/`, không commit vào Git):
1. `LMS_DB_PATH`
2. `DEMO_DATA_DIR/lms.db`
3. `RUNTIME_DIR/lms.db`
4. Mặc định: `runtime/<DEMO_PROFILE>/lms.db`

## Lệnh chạy và kiểm thử
```powershell
# Nạp cấu hình profile thống nhất
. ./common/Set-DemoProfile.ps1 -Profile hub_3app

# Chạy dịch vụ LMS (cổng 8002)
./.venv/Scripts/python.exe -m uvicorn services.lms.app:app --host 127.0.0.1 --port 8002

# Chạy unit test (gồm nhận lặp tuần tự, xung đột 409 và 32 request đồng thời)
./.venv/Scripts/python.exe -m pytest tests/test_lms.py -v
```

## Phản hồi chính theo contract
- `GET /health` → `200 {"status": "ok", "service": "lms"}`
- `POST /enrollments`:
  - Tạo mới → `201` (có `enrollment_id`, `event_id`, `registration_id`, `status: "ENROLLED"`).
  - Trùng `event_id` và khớp nội dung nghiệp vụ → `200` (trả lại bản ghi cũ, không tăng số bản ghi).
  - Trùng `event_id` khác nội dung hoặc trùng `registration_id` khác `event_id` → `409 EVENT_CONFLICT`.
  - Thiếu hoặc sai định dạng trường → `422 VALIDATION_ERROR`.
- `GET /enrollments?event_id=...&registration_id=...` → `200 {"items": [...]}`