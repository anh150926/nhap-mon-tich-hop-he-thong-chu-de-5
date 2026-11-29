# services/academic

**Chủ trì:** TV1. **Mã việc:** ACA01.

- `app.py`: tạo FastAPI, nhận/trả HTTP và health trên cổng 8001.
- `schemas.py`: DTO/validation riêng.
- `repository.py`: lưu/truy vấn SQLite, ràng buộc chống trùng.

Academic sở hữu hai client; tách validate/lưu đăng ký khỏi gọi tích hợp. P2P map trong p2p_client; chế độ Hub chỉ biết URL/contract Hub.

Bắt đầu bằng contract và unit test theo ca đã ghi. Hàm `create_app()` hiện chủ động báo chưa cài đặt, không có endpoint trả thành công giả. DB/log được sinh khi triển khai runner/repository, không tạo DB rỗng để coi là đã hoàn thành.

Các tệp khung không chứng minh đầu việc đã hoàn thành. Contract chính nằm ở [API_CONTRACT.md](../../docs/API_CONTRACT.md).
