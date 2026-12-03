# TC-07 — Lỗi từng phần khi dừng Finance trên kiến trúc Hub

Chủ trì: TV2. Mã việc: FAILH. Cấu hình: `ARCH=HUB`, `ENABLE_NOTIFICATION=1` (`hub_4app`), dừng Finance trước khi gửi.

**Trạng thái: Đạt kỹ thuật (chờ TV3 review).**

- Phiên bản/commit nền: `fd9914f` (nhánh `feat/tv2-failh-spof-partial`)
- Môi trường: Windows 11, Python 3.15.0
- Thời điểm chạy: `2026-12-03T22:22:54+07:00`
- Input: `TC-VALID-05` (`SV005`, `THHT02`, `2026-1`)
- `event_id`: `c1bbd6bb-8608-4ff7-9ecf-98a1e69f1f8d`
- `registration_id`: `c9e997f2-fe27-4cbc-a506-5e1da4ab0f86`
- Kết quả thực tế: Academic trả `200` với `integration_status = PARTIAL`. LMS (`ENROLLED`) và Notification (`SIMULATED`, khớp `event_id`/`registration_id`) đều `SUCCESS`, Finance `FAILED` (`TIMEOUT`); `GET /logs` tại Hub ghi nhận đủ 3 bản ghi (`lms: SUCCESS`, `finance: FAILED`, `notification: SUCCESS`). Sau khi bật lại Finance, truy vấn hóa đơn theo ID có `0` bản ghi, còn LMS và Notification giữ nguyên dữ liệu — xác nhận không tự rollback và không tự gửi bù.
- Bằng chứng đính kèm: `before.json`, `request.json`, `response.json`, `after.json`, `logs.txt`.
