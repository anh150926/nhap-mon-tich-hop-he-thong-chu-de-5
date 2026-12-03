# Dữ liệu sinh khi chạy

DB/log runtime do service và runner tạo; chỉ README này được giữ trong Git. Mỗi ứng dụng sở hữu DB riêng, không đọc chéo DB.

| Profile | Dữ liệu |
|---|---|
| p2p_3app | Academic, LMS, Finance |
| p2p_4app | Academic, LMS, Finance, Notification |
| hub_3app | Academic, LMS, Finance và log Hub |
| hub_4app | Cấu hình dự kiến; chờ EXTH |

Runner/profile helper đặt đường dẫn riêng dưới runtime; cụm kiểm thử dùng thư mục tạm riêng. Chạy service không nạp profile có thể tạo DB dưới runtime/default theo mặc định module; không dùng dữ liệu đó thay bằng chứng kiểm thử.

`scripts/reset_demo.py` đã hoạt động: chỉ reset các DB đã liệt kê của profile được chọn, sau khi cụm dừng. Bỏ `--yes` để xem trước; chỉ thêm `--yes` khi muốn bỏ dữ liệu demo. Không xóa DB đang được dịch vụ sử dụng.

Bằng chứng cần giữ được xuất thành JSON/TXT/ảnh dưới [evidence](../evidence/README.md); không commit DB/log runtime hoặc dùng DB rỗng để chứng minh ca đã đạt.
