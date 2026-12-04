# TC-02 — Kết quả kiểm thử Baseline Hub-and-Spoke (3 ứng dụng)

> E2EH đã chốt kỹ thuật ngày 02/12 theo [quyết định](../../docs/CHOT_KY_THUAT_TV1.md). Môi trường/ID/commit bên dưới là metadata lượt TV2 cung cấp; không thay bằng môi trường của lượt kiểm tra lại. Snapshot bản ghép trước EXTH nằm ở [baseline.json](../../evidence/baseline_3app/hub/20261202_merged/baseline.json).

Chủ trì: TV2. Mã việc: E2EH. Cấu hình/tình huống: `ARCH=HUB`, `ENABLE_NOTIFICATION=0`, `DEMO_PROFILE=hub_3app`.

**Trạng thái: Đạt (PASSED).** Tham chiếu `docs/TEST_MATRIX.md` và `docs/API_CONTRACT.md`.

- **Phiên bản/snapshot:** Commit `4903930` (nhánh `develop`), lưu baseline tại `evidence/baseline_3app/hub/`.
- **Môi trường/Python/dependencies:** Windows (`win32`), Python `3.15.0`, `pytest 9.2.0`, `anyio 4.16.0`, `fastapi`, `uvicorn`, `httpx`, SQLite độc lập (`academic.db`, `lms.db`, `finance.db`, `hub_logs.db`).
- **Người chạy/reviewer/thời điểm:** Người chạy: TV2 | Reviewer được phân công E2EH: TV3; kết quả đã chốt kỹ thuật theo hồ sơ hiện hành | Thời điểm: `2026-12-02`.
- **Input, event_id/registration_id:** Chạy 3 ca hợp lệ trong `data/test_cases.json` (`valid_registrations[0..2]`, gồm ca 3 tín chỉ `1.500.000 VND` và ca 4 tín chỉ `2.200.000 VND`).
  - Ca 1: `event_id = 24fc7c90-548d-4f61-ae28-8b93f7535e2f`, `registration_id = 5adac23f-3c8e-4037-9ccc-703f934490cc`
  - Ca 2: `event_id = f8369a93-6cbb-4a93-9977-2e38b751d813`, `registration_id = 7dcd4653-a3d0-4a7e-bd07-32438c538c50`
  - Ca 3: `event_id = ec291bef-dff5-48af-b96d-196efbdc61be`, `registration_id = 3ae39975-ad1c-4307-a413-00ee9ea05733`
- **Điều kiện trước và dữ liệu before:** Cụm 4 dịch vụ thật (`Academic`, `Integration Hub`, `LMS`, `Finance`) khởi động sạch trên các cổng và tệp SQLite riêng; kiểm tra `GET` trước khi chạy (`before.json`) đều trả danh sách rỗng (`[]`).
- **Bước thực hiện:**
  1. Khởi động cụm thật `ARCH=HUB`, `ENABLE_NOTIFICATION=0` qua `tests/test_e2e_hub.py`.
  2. Gửi `POST /registrations` tới `Academic` cho 3 ca hợp lệ; kiểm tra phản hồi `201` và `integration_status = SUCCESS`.
  3. Đối soát `GET /registrations`, `GET /enrollments`, `GET /invoices` theo `event_id`/`registration_id` và `GET /logs?event_id=...` tại Hub.
  4. Chạy bổ sung ca restart cụm (`persistence`) để xác nhận dữ liệu và `hub_logs.db` không bị mất.
- **Kỳ vọng:** Mỗi đăng ký hợp lệ trả `201 SUCCESS`, tạo đúng 1 bản ghi ở `Academic`, 1 ghi danh `ENROLLED` ở `LMS`, 1 hóa đơn `CREATED` đúng học phí ở `Finance`, khớp 2 ID trên cả 3 ứng dụng và có đúng 2 delivery log (`lms`, `finance`) tại Hub.
- **Kết quả thực tế/sai khác:** Đạt `6 passed in 23.86s` (`tests/test_e2e_hub.py`), không có sai khác so với hợp đồng API; toàn bộ tiến trình con tự dọn sạch sau teardown.
- **Nhận xét:** Baseline Hub 3 ứng dụng chạy ổn định, ghép `LOG01` thật khớp contract; đủ điều kiện đóng băng trước khi làm nhánh mở rộng `EXTH`.
- **Bằng chứng:** Lưu tại `evidence/baseline_3app/hub/TC-02/` (gồm đầy đủ `request.json`, `response.json`, `before.json`, `after.json`, `case.json`, `logs.txt` cho từng ca) và `evidence/baseline_3app/hub/persistence/`.
