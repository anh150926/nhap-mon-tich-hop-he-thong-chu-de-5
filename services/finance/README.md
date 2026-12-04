# Finance Service

**Chủ trì:** TV3. **Mã việc:** FIN01.

Finance chạy tại cổng 8003 và sở hữu bảng giá cùng phép tính học phí. Service cung cấp:

- `GET /health`: trạng thái sẵn sàng của Finance.
- `POST /invoices`: nhận `payer_id`, `course_ref`, `credits`, `semester` cùng `event_id` và `registration_id`; tự tra giá và tính `amount` bằng số nguyên VND.
- `GET /invoices`: trả `items`, có thể lọc theo `event_id` hoặc `registration_id`.

Bảng giá được đọc từ `SEED_FILE` (mặc định `data/seed_data.json`). Database dùng `FINANCE_DB_PATH` nếu đặt; nếu không, service dùng `DEMO_DATA_DIR`, rồi `RUNTIME_DIR`, hoặc thư mục profile mặc định dưới `runtime/`. Mỗi hóa đơn giữ snapshot `unit_price` và `amount`; gửi lại cùng event/payload trả hóa đơn cũ, còn xung đột trả `409 EVENT_CONFLICT`.

Các bài test FIN01 nằm ở `tests/test_finance.py`. Các test hồi quy cho request đồng thời, snapshot sau đổi giá/khởi tạo lại app, lọc registration ID và profile seed/runtime đã được bổ sung và FIN01 đã chốt kỹ thuật; xem [rà soát hiện tại](../../docs/RA_SOAT_BO_SUNG_TV1_20261202.md).

Chạy độc lập từ thư mục gốc repo:

```powershell
. ./common/Set-DemoProfile.ps1 -Profile p2p_3app
./.venv/Scripts/python.exe -m uvicorn services.finance.app:create_app --factory --host 127.0.0.1 --port 8003
```
