# Khung ghi nhận thay đổi khi thêm Notification

Chủ trì: TV1/EXTP, TV2/EXTH; TV3 kiểm tra đối soát. **Chưa có baseline chạy đạt hoặc diff thực nghiệm.**

Lưu baseline P2P sau E2EP và Hub sau E2EH trước khi viết adapter tương ứng. Bộ khung hiện tại chưa có adapter/route Notification, không phải baseline đã nghiệm thu. Có thể dùng snapshot nếu chưa có commit phù hợp; không tự commit/tag để lấp bằng chứng.

| Kiến trúc | Phiên bản trước/sau | Tệp/hàm/config đổi | Lý do | Ứng dụng cũ phải sửa | Bằng chứng |
|---|---|---|---|---|---|
| P2P | Chưa ghi | Chưa đo | — | Chưa xác minh | Chưa có |
| Hub | Chưa ghi | Chưa đo | — | Chưa xác minh | Chưa có |

Tách mã Notification mới khỏi mã tích hợp phải sửa; không ép kết luận 0 dòng nếu thực tế có thay đổi. Đếm dòng chỉ bổ sung cho phân tích thành phần/trách nhiệm.
