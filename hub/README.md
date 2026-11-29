# hub

**Chủ trì:** TV2; module logger: TV3. **Mã việc:** HUB01, MAP01, LOG01, EXTH.

`app.py`, `router.py`, `transformers.py`, `routes.json` do TV2 sửa. `logger.py` do TV3 sửa; hai người chốt interface trước khi code. `routes.json` là hình dạng cấu hình dự thảo, parser chưa được triển khai.

Baseline chỉ có LMS và Finance; chưa có route/mapper Notification. Lưu baseline thật ở E2EH trước EXTH, không dùng bộ khung làm baseline thành công. Không đặt công thức học phí hay truy cập chéo DB vào Hub.

Các tệp khung không chứng minh đầu việc đã hoàn thành. Contract chính nằm ở [API_CONTRACT.md](../docs/API_CONTRACT.md).
