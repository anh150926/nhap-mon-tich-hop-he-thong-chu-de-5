# Notification — dịch vụ thông báo giả lập

**Chủ trì:** TV3 / NOT01. Dịch vụ đã có SQLite bền vững và test, dùng `channel=mock`, lưu trạng thái `SIMULATED`; không gửi email hoặc SMS thật.

- `GET /health`
- `POST /notify`
- `GET /notifications?event_id=...&registration_id=...`

Thông báo mới trả 201; nhận lặp đúng nội dung trả 200 và bản ghi cũ. Trùng event khác nội dung hoặc trùng registration cho event khác trả 409/EVENT_CONFLICT. Payload sai hoặc channel khác mock trả 422/VALIDATION_ERROR. Payload theo [API contract](../../docs/API_CONTRACT.md).

DB ưu tiên `NOTIFICATION_DB_PATH`, rồi `DEMO_DATA_DIR`/`RUNTIME_DIR`; nếu không nạp cấu hình thì dùng `runtime/default/notification.db`. Helper profile đặt đường dẫn riêng thống nhất cho cả cụm:

```powershell
. ./common/Set-DemoProfile.ps1 -Profile p2p_4app
./.venv/Scripts/python.exe -m uvicorn services.notification.app:app --host 127.0.0.1 --port 8004
./.venv/Scripts/python.exe -m pytest tests/test_notification.py -q
```

Notification đã được ghép vào P2P 4-app. Tích hợp qua Hub thuộc EXTH của TV2 và vẫn chờ triển khai; NOT01 hoàn thành không có nghĩa Hub 4-app đã chạy.
