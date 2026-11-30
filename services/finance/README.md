# services/finance

**Chủ trì:** TV3. **Mã việc:** FIN01.

- `app.py`: tạo FastAPI, nhận/trả HTTP và health trên cổng 8003.
- `schemas.py`: DTO/validation riêng.
- `repository.py`: lưu/truy vấn SQLite, ràng buộc chống trùng.

Dùng billing.py cho công thức và tra đơn giá của Finance; không chuyển nghiệp vụ này sang Academic/Hub.

Bắt đầu bằng contract và unit test theo ca đã ghi. Hàm `create_app()` hiện chủ động báo chưa cài đặt, không có endpoint trả thành công giả. DB/log được sinh khi triển khai runner/repository, không tạo DB rỗng để coi là đã hoàn thành.

Các tệp khung không chứng minh đầu việc đã hoàn thành. Contract chính nằm ở [API_CONTRACT.md](../../docs/API_CONTRACT.md).
