# TV1 — đối chiếu hai baseline để bàn giao CMP01

> Bảng baseline dưới đây là lịch sử ngày 02/12, trước EXTH/CMP01. Đối soát hiện tại đủ bốn cấu hình đã review ngày 03/12 tại [connection_counts.md](../connection_counts.md); không dùng ô chờ bên dưới làm trạng thái hiện hành.

Ngày chạy thực tế 02/12/2026, venv mới trên một máy. [JSON đối chiếu](../../evidence/tv1_until_0612_20261202/baseline_compare.json).

Hai lượt đều đăng ký SV001/THHT01/2026-1, trả 201/SUCCESS, có một ghi danh ENROLLED và một hóa đơn CREATED, 3 tín chỉ × 500000 = 1500000 VND. Các trường nghiệp vụ trích từ GET thực tế khớp nhau. UUID giữa hai lượt khác nhau; trong mỗi lượt, event_id và registration_id khớp Academic/LMS/Finance.

| Cấu hình | Quan hệ nghiệp vụ | POST nội bộ khi thành công, không retry | Dữ liệu |
|---|---:|---:|---|
| P2P 3-app | 2 | 2 | Ghi danh/hóa đơn đúng |
| Hub 3-app | 3 | 3 | Cùng dữ liệu nghiệp vụ; thêm hai log delivery tại Hub |
| P2P 4-app | 3 | 3 | Có Notification mock; đã chạy riêng |
| Hub 4-app | Chờ EXTH | Chưa đo | Chưa có route Notification |

Không tính caller/health/GET quan sát/response là quan hệ nghiệp vụ mới. Bảng này là đóng góp baseline của TV1, không tự nghiệm thu CMP01 bốn cấu hình hoặc sửa script TV3. TV3 cần nhận EXTH để hoàn thiện script compare_results.py và bảng connection_counts.md.
