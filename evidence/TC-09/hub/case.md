# TC-09/hub — Kết quả kiểm thử Input sai & đăng ký trùng (Hub)

> E2EH đã chốt kỹ thuật ngày 02/12 theo [quyết định](../../../docs/CHOT_KY_THUAT_TV1.md). Môi trường/ID/commit bên dưới là metadata lượt TV2 cung cấp; không thay bằng môi trường của lượt kiểm tra lại. Snapshot bản ghép trước EXTH nằm ở [baseline.json](../../../evidence/baseline_3app/hub/20261202_merged/baseline.json).

Chủ trì: TV2. Mã việc: E2EH. Cấu hình/tình huống: `ARCH=HUB`, `ENABLE_NOTIFICATION=0`, `DEMO_PROFILE=hub_3app` — input sai/trùng.

**Trạng thái: Đạt (PASSED).** Tham chiếu `docs/TEST_MATRIX.md` và `docs/API_CONTRACT.md`.

- **Phiên bản/snapshot:** Commit `4903930` (nhánh `develop`), lưu tại `evidence/baseline_3app/hub/TC-09/hub/`.
- **Môi trường/Python/dependencies:** Windows (`win32`), Python `3.15.0`, `pytest 9.2.0`, `anyio 4.16.0`, `fastapi`, `uvicorn`, `httpx`, SQLite độc lập (`academic.db`, `lms.db`, `finance.db`, `hub_logs.db`).
- **Người chạy/reviewer/thời điểm:** Người chạy: TV2 | Reviewer được phân công E2EH: TV3; kết quả đã chốt kỹ thuật theo hồ sơ hiện hành | Thời điểm: `2026-12-02`.
- **Input, event_id/registration_id:**
  - Bản ghi gốc hợp lệ (`valid_registrations[0]`): `event_id = 1f6c75f9-4c73-482c-be27-9f61eca0cd6f`, `registration_id = 29723d9e-e0b2-431c-96a6-c4266f713567`.
  - Ca trùng: gửi lại nguyên payload `valid_registrations[0]`.
  - Ca input sai tại Academic: toàn bộ `invalid_registrations` trong `data/test_cases.json` kèm các ca dư/sai kiểu (`credits=3`, `amount=1`, `student_id=True`).
  - Ca sự kiện sai gửi thẳng Hub: `POST /events/register` với `credits=0`, `notification_recipient=""`.
- **Điều kiện trước và dữ liệu before:** Cụm 4 dịch vụ thật đã có đúng 1 đăng ký hợp lệ ban đầu (`1` bản ghi ở Academic, `1` ở LMS, `1` ở Finance, `2` log ở Hub — lưu trong `before.json`).
- **Bước thực hiện:**
  1. Gửi lặp lại `POST /registrations` với cùng `(student_id, course_code, semester)` để kiểm tra chặn trùng.
  2. Gửi lần lượt các payload sai tới `POST /registrations` của Academic.
  3. Gửi trực tiếp sự kiện chuẩn bị sai cấu trúc tới `POST /events/register` của Integration Hub.
  4. Đối soát `GET /registrations`, `GET /enrollments`, `GET /invoices`, `GET /logs` trước và sau mỗi yêu cầu.
- **Kỳ vọng:** Trùng nghiệp vụ trả `409 REGISTRATION_EXISTS` (giữ nguyên `event_id` cũ); input sai tại Academic trả `422 VALIDATION_ERROR`; sự kiện sai tại Hub trả `422`; không dispatch thêm sang LMS/Finance và dữ liệu `after` hoàn toàn bằng `before`.
- **Kết quả thực tế/sai khác:** Đạt (`tests/test_e2e_hub.py::test_hub_invalid_and_duplicate_do_not_dispatch` — `PASSED`), không có sai khác; toàn bộ `after == before` trên cả 4 dịch vụ.
- **Nhận xét:** Cả Academic và Integration Hub đều chặn chặt dữ liệu sai/trùng trước khi phát sinh ghi nhận hoặc log dư thừa.
- **Bằng chứng:** Lưu tại `evidence/baseline_3app/hub/TC-09/hub/` (gồm `request.json`, `response.json`, `before.json`, `after.json`, `case.json`, `logs.txt`).
