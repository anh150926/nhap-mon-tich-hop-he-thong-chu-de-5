# hub

**Chủ trì:** TV2 (`HUB01`, `MAP01`, `EXTH`); module logger: TV3 (`LOG01`).

- `app.py`: FastAPI trên cổng `8000` (`POST /events/register`, `GET /logs`, `GET /health`), kiểm tra schema canonical nghiêm ngặt (`credits` nguyên dương, từ chối `bool`/chuỗi/số thực; bắt buộc `notification_recipient` không rỗng ngay từ baseline; trả `422 VALIDATION_ERROR` trước khi gọi đích).
- `router.py` & `routes.json`: nạp cấu hình route baseline bắt buộc (`lms`, `finance`), gửi tuần tự từng đích, kiểm tra ACK HTTP 2xx theo contract (sai trả `FAILED` / `INVALID_RESPONSE` và giữ `http_status` thật), không dừng các đích còn lại khi một đích lỗi.
- `transformers.py`: ánh xạ sự kiện canonical sang schema LMS và Finance; không đặt công thức học phí hay truy cập chéo DB vào Hub.
- `logger.py`: do TV3 cài đặt theo interface `record_delivery(...)` và `list_deliveries(event_id=None)` (DB riêng qua `HUB_LOG_DB_PATH`). LOG01 đã có SQLite bền vững và test; fallback bộ nhớ trong router chỉ phục vụ tình huống logger lỗi/không dùng được, không thay bằng chứng log SQLite.

Baseline E2EH đã lưu và kiểm chứng. Baseline giữ hai đích LMS/Finance. Khi ENABLE_NOTIFICATION=1, Hub thêm route/mapper Notification; EXTH đã ghép qua PR #22 và kiểm chứng TC-04 cùng smoke hub_4app ngày 03/12. Contract chính nằm ở [API_CONTRACT.md](../docs/API_CONTRACT.md).

## Biến môi trường
- `LMS_BASE_URL` / `LMS_URL` (mặc định `http://127.0.0.1:8002`)
- `FINANCE_BASE_URL` / `FINANCE_URL` (mặc định `http://127.0.0.1:8003`)
- `HUB_TARGET_TIMEOUT` / `TARGET_TIMEOUT_SECONDS` (mặc định `2.0` giây/đích)
- `HUB_LOG_DB_PATH` (ưu tiên biến này, rồi `DEMO_DATA_DIR`/`RUNTIME_DIR`; mặc định khi chưa nạp profile là `runtime/default/hub_logs.db`)

## Lệnh chạy và kiểm thử
```powershell
# Nạp cấu hình profile thống nhất
. ./common/Set-DemoProfile.ps1 -Profile hub_3app

# Chạy Integration Hub (cổng 8000)
./.venv/Scripts/python.exe -m uvicorn hub.app:app --host 127.0.0.1 --port 8000

# Chạy unit test mapper, router, ACK và validation (mock transport)
./.venv/Scripts/python.exe -m pytest tests/test_transformers.py -v

# Chạy kiểm thử E2E baseline Hub 3 ứng dụng (TC-02, TC-09/hub, persistence, missing_price)
./.venv/Scripts/python.exe -m pytest tests/test_e2e_hub.py -v
```

## Phản hồi mẫu theo contract (không thay bằng chứng E2E)
- `GET /health` → `200 {"status": "ok", "service": "hub"}`
- `POST /events/register` → `200` khi `SUCCESS`/`PARTIAL`, `502` khi `FAILED`, `422` với `error.code = "VALIDATION_ERROR"` khi đầu vào sai.
- `GET /logs?event_id=<event_id>` → `200 {"items": [...]}`
