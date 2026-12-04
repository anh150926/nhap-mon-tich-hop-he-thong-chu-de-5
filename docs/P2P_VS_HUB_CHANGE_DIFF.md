# Thay đổi khi thêm Notification — đối chiếu thực tế

EXTP đã chốt kỹ thuật theo hồ sơ hiện hành; baseline trước và source snapshot sau được giữ nguyên. Reviewer được phân công là TV3, không ghi thay người đó đã chạy hoặc ký. TV2/EXTH đã bàn giao ae987f5 và được ghép qua PR #22 ngày 03/12. Kết quả Hub được kiểm tra riêng bằng TC-04 và smoke Hub4, không suy ra từ P2P. CMP01 đã đối soát bốn cấu hình; xem [trạng thái hiện hành 04/12](TV1_DEN_0812.md).

| Phần | Trước | Sau | Nguồn đối chiếu |
|---|---|---|---|
| Backend P2P | Academic→LMS/Finance; Notification bị chặn | Academic thêm adapter /notify và bật app P2P 4 app | [Patch](../evidence/p2p_extension/20261201_tv1/integration_changes.patch) |
| Event gốc/schema | Đã đủ recipient, tên, học phần, kỳ | Giữ nguyên | Hai source snapshot |
| LMS/Finance/Notification service | Service độc lập | Giữ nguyên code/nghiệp vụ | Hash từng file trong run.json |
| Config chung | Có ENABLE_NOTIFICATION và URL Notification | Dùng cờ/URL đã có, không thêm biến | common/config.py không đổi |
| Kiểm thử | E2EP ba app và harness riêng | Harness bật thêm process; test client/TC-03/TC-06 mới | source_changes và full_suite.xml |
| Quan hệ nội bộ P2P | 2 | 3 | TC-03, GET/log thực tế |
| Hub | Baseline E2EH 78716ca, hai route LMS/Finance | Thêm Notification trong hub/router.py, hub/routes.json và hub/transformers.py | [Diff](../evidence/TC-04/diff_hub.txt), [review](../evidence/github_sync_20261203/run.json) |

Backend P2P thay đúng 2 tệp: services/academic/app.py bỏ chặn cấu hình bốn app; services/academic/p2p_client.py thêm mapping và ACK Notification. Không thay công thức Finance, DTO event hay app cũ tại đích. Dữ liệu thông báo lấy từ event đã có; chỉ nói đã ghi nhận yêu cầu, không nói học phí thành công.

Baseline trước: [evidence/baseline_3app/p2p/20261201_tv1](../evidence/baseline_3app/p2p/20261201_tv1/run.json). Sau: [evidence/p2p_extension/20261201_tv1](../evidence/p2p_extension/20261201_tv1/run.json). Đếm dòng trong patch chỉ bổ sung; phân tích chính là nơi sở hữu thay đổi. Bản gói sau còn chứa công cụ chuẩn bị PACK01 mới; không cộng công cụ đóng gói vào số tệp backend tích hợp phải sửa.
