# TC-05 — Lỗi SPOF khi dừng Integration Hub

Chủ trì: TV2. Mã việc: FAILH. Cấu hình: `ARCH=HUB`, `ENABLE_NOTIFICATION=1` (`hub_4app`), dừng Hub trước khi gửi.

**Trạng thái: Đạt kỹ thuật (chờ TV3 review).**

- Phiên bản/commit nền: `fd9914f` (nhánh `feat/tv2-failh-spof-partial`)
- Môi trường: Windows 11, Python 3.15.0
- Thời điểm chạy: `2026-12-03T22:22:34+07:00`
- Input: `TC-VALID-03` (`SV003`, `THHT03`, `2026-1`)
- `event_id`: `855d826e-78c0-4565-9cc2-31e8fef488cb`
- `registration_id`: `3030d90f-a540-44d1-910c-6431d962c141`
- Thời gian phản hồi: `2.2s` (đạt ngưỡng ≤ 8s)
- Kết quả thực tế: Sau khi dừng Hub, 4 dịch vụ còn lại vẫn `200/ok`. Academic trả `503` với `integration_status = FAILED` (lưu 1 bản ghi FAILED tại Academic), LMS / Finance / Notification đều có `0` bản ghi mới; `GET /logs` không gọi được khi Hub dừng. Sau khi bật lại Hub, các dịch vụ đích và `GET /logs` vẫn có `0` bản ghi — xác nhận không tự gửi bù ngoài chính sách hiện có.
- Bằng chứng đính kèm: `before.json`, `request.json`, `response.json`, `after.json`, `logs.txt`.
