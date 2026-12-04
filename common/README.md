# common

**Chủ trì:** TV1. **Mã việc:** CFG01.

`config.py`: kiểm tra ARCH/cờ Notification, URL, timeout và runtime; `http_client.py`: gửi đúng một POST, không tự retry/chuyển hướng, chuẩn hóa lỗi; `logger.py`: JSON log stderr có event_id/timestamp. Không đặt schema LMS/Finance hoặc công thức học phí vào common.

`load_settings()` đọc biến môi trường, không tự nạp `.env`. Đường dẫn tương đối tính từ gốc dự án; không tạo DB/thư mục lúc import. `*_BASE_URL` tương thích code TV2, là alias của `*_URL`; đặt cả hai khác nhau sẽ báo lỗi cho URL được nạp. Ở ARCH=HUB chỉ nạp URL Academic/Hub, không đọc hay kiểm tra URL đích. `DEMO_DATA_DIR` ưu tiên hơn `RUNTIME_DIR`; nếu không đặt thì suy ra profile từ ARCH/cờ Notification. Hub chờ mặc định 8 giây; từng đích chờ 2 giây. Đây là connect/read timeout của thư viện HTTP, không phải giới hạn tuyệt đối cho toàn giao dịch.

`post_json(url, payload, timeout_seconds)` trả `status`, `http_status`, `error`, `duration_ms`, `body`. Không có HTTP response thì http_status=null; lỗi TIMEOUT/CONNECTION_ERROR/REQUEST_ERROR. HTTP lỗi giữ mã thật và đọc error.code nếu có. Response 2xx không phải JSON object bị đánh dấu INVALID_RESPONSE; client nghiệp vụ kiểm tra ID/trạng thái tiếp. Hub TV2 dùng `HUB_TARGET_TIMEOUT`; khi đổi timeout, đặt biến này bằng `TARGET_TIMEOUT_SECONDS` và tăng `HUB_TIMEOUT_SECONDS` theo ngân sách ba đích cộng dự phòng.

Kiểm tra: `python -m pytest tests/test_common.py -q`. Bàn giao và giới hạn: [TV1 đến 08/12](../docs/TV1_DEN_0812.md). Contract chính: [API_CONTRACT.md](../docs/API_CONTRACT.md).

Để tránh mỗi service ghi một thư mục mặc định khác nhau, dot-source `Set-DemoProfile.ps1 -Profile p2p_3app` (hoặc hub_3app) trong từng terminal. Script đặt URL và cả alias, đường dẫn runtime/DB tuyệt đối, seed và timeout; hỗ trợ BasePort cho cụm kiểm thử tách cổng. Không start/reset/kill dịch vụ. Cả P2P 3-app, Hub 3-app, P2P 4-app và Hub 4-app đã có kiểm chứng HTTP riêng; EXTH đã đạt. Bật profile vẫn phải có đủ dịch vụ/route/mapper; ca lỗi Hub4 còn theo FAILH. Xem [hướng dẫn ghép nối](../docs/HUONG_DAN_GHEP_NOI.md).
