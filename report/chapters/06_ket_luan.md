# Chương 6. Kết luận, hạn chế, hướng cải tiến và AI

Chủ trì: TV3 / REP03. Kết luận chỉ áp dụng cho demo và các case dẫn tại [Chương 5](05_kiem_thu_so_sanh.md).

## 6.1. Kết luận

Trong luồng có một nguồn Academic, P2P có 2 quan hệ ở baseline ba app và 3 khi thêm Notification; Hub có 3 và 4. Số POST nghiệp vụ nội bộ trong một giao dịch thành công cũng lần lượt là 2/3/3/4, không phải tổng HTTP request của test run. Hub log chỉ ghi lần Hub gọi đích, không chứa POST Academic→Hub.

Cả hai kiến trúc có luồng thành công và phần mở rộng được kiểm tra. P2P đặt mapping/địa chỉ đích ở client Academic; Hub nhận event chuẩn rồi route/map tới LMS, Finance, Notification. Academic chỉ gọi Hub, còn route tập trung ở Hub. Diff demo cho thấy thêm Notification sửa client Academic trong P2P, sửa route/mapper Hub trong Hub; cả hai dùng lại dịch vụ NOT01 đã có ở baseline.

TC-05 xác nhận Hub là điểm lỗi đơn của luồng Hub đã thử: Hub dừng thì Academic trả 503/FAILED, đích không có dữ liệu mới, không tự replay. TC-06/07 cho thấy khi Finance lỗi, đích còn lại vẫn được thử; trạng thái PARTIAL được lưu và không tự rollback/gửi bù. Suite 237 test và bốn smoke profile thuộc lượt một môi trường ngày 04/12/2026, không phải benchmark hoặc cross-check ba thành viên.

Bản ghép Git sau đó đạt 282 test trong venv mới; kết quả này được ghi riêng tại [hồ sơ tích hợp](../../evidence/git_sync_20261204/README.md), không cộng với 237 test GUIDE01 hoặc 280 test TV1 trước ghép.

## 6.2. Hạn chế

- **HTTP đồng bộ:** Các lời gọi nghiệp vụ chạy tuần tự; timeout có thể kéo dài phản hồi. Chưa benchmark để định lượng.
- **Hub đơn lẻ:** Không có dự phòng, load balancing hay failover; TC-05 cho thấy ảnh hưởng trong cấu hình đã thử.
- **Không tự phục hồi:** PARTIAL/FAILED được lưu để quan sát; demo không retry, replay hay rollback khi dịch vụ phục hồi.
- **Dữ liệu nhỏ, giả lập:** Seed có 5 sinh viên, 3 học phần, giá minh họa; không đại diện dữ liệu/tải thật.
- **Lưu trữ cục bộ:** Service dùng SQLite và runtime riêng; không phải kho production, sao lưu hay thiết kế vận hành nhiều máy. Giữ dữ liệu sau restart phụ thuộc đường dẫn DB/runtime.
- **Bảo mật:** Demo không có xác thực/phân quyền; chỉ dùng dữ liệu giả lập trong môi trường thử nghiệm.
- **Notification:** Chỉ ghi SIMULATED, không gửi email/SMS.
- **Tái lập nhiều máy:** GUIDE01 xác nhận một lượt cài sạch/bốn profile trên một môi trường; chưa xác nhận đủ ba thành viên tự chạy.

## 6.3. Hướng cải tiến

Đây là đề xuất, chưa phải chức năng đã triển khai.

| Hướng | Khi cần | Hướng kỹ thuật |
|---|---|---|
| Retry/replay có kiểm soát | Cần xử lý lại sau timeout | Outbox/hàng đợi, backoff, giới hạn retry, giữ ID/idempotency |
| Bất đồng bộ | Cần tách thời gian sống hoặc giảm chờ | Message broker, consumer idempotent |
| Giảm SPOF Hub | Cần tính sẵn sàng cao hơn | Nhiều Hub, load balancer, health/readiness, lưu trạng thái phù hợp |
| Quan sát xuyên dịch vụ | Cần lần lỗi/latency theo event | Correlation ID, structured logging, distributed tracing |
| Bảo vệ API | Có người dùng/dữ liệu thật | Authentication, authorization, TLS, quản lý secret |
| Đánh giá hiệu năng | Cần so sánh tải | Benchmark có tải, nhiều lượt, percentile latency và cấu hình máy ghi rõ |

## 6.4. Khai báo công cụ AI

| Công cụ | Mục đích sử dụng thực tế | Ghi chú |
|---|---|---|
| OpenAI Codex (mô hình GPT-6) | Hỗ trợ đọc code/evidence, tổng hợp kết quả có sẵn, soạn chương 5–6 và sequence diagram cho REP03 | Không tạo ID, số đo hay kết quả test; tác giả cần kiểm tra lại với evidence gốc |

Thành viên phụ trách cần đọc, sửa và chịu trách nhiệm với nội dung AI hỗ trợ trước khi nộp. Số liệu lấy từ artifact kiểm thử trong repo.

## Nguồn

[API contract](../../docs/API_CONTRACT.md) · [Test matrix](../../docs/TEST_MATRIX.md) · [bảng quan hệ](../connection_counts.md) · [P2P client](../../services/academic/p2p_client.py) · [Hub router](../../hub/router.py) · [diff mở rộng](../../docs/P2P_VS_HUB_CHANGE_DIFF.md)
