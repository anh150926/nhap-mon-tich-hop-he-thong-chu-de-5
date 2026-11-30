# Đề cương báo cáo Chủ đề 05

Đây là khung để viết sau khi triển khai, chưa phải báo cáo kết quả. Chỉ điền số liệu, ảnh, phiên bản và nhận xét sau khi có bằng chứng. TV3 ghép bản chung từ nội dung từng thành viên; hoàn tất trước buổi chốt 07/12.

## Chương 1. Bài toán, mục tiêu và phạm vi — TV1

- Bài toán đăng ký học phần qua Academic, LMS, Finance; Notification là bước mở rộng.
- Mục tiêu so sánh cùng nghiệp vụ bằng hai cách tích hợp, các sản phẩm cần nộp.
- Phân biệt yêu cầu của đề với lựa chọn nhóm; dữ liệu giả lập, mô hình nhỏ và phần ngoài phạm vi.

## Chương 2. Cơ sở lý thuyết và tiêu chí — TV1

- EAI, P2P, Hub-and-Spoke, mapping/routing và coupling.
- Khả năng mở rộng, chi phí tích hợp/bảo trì, quản trị và SPOF; điều kiện/giới hạn từng kết luận.
- Công thức đủ cặp `N(N−1)/2` so với `N` kênh; quy ước hướng, số ứng dụng, phân biệt với demo một nguồn và request HTTP.
- Trích nguồn đã đọc; bậc hai không phải cấp số nhân.

## Chương 3. Thiết kế chung — TV2, cả nhóm cung cấp phần dịch vụ

- Nghiệp vụ chung, dữ liệu seed và vai trò từng ứng dụng.
- Contract request/response, định danh, mapping schema; Finance tự tính tiền.
- Quy tắc SUCCESS/PARTIAL/FAILED, timeout, nhận lặp và giới hạn phục hồi.

## Chương 4. Triển khai hai kiến trúc — TV2 ghép, TV1 cung cấp phần P2P

- Sơ đồ P2P ba/bốn ứng dụng (TV1) và Hub ba/bốn ứng dụng (TV2); cổng/API/mũi tên khớp code.
- Vị trí client, mapper, router và logger ở mỗi cách; cấu hình chạy.
- Sequence diagram cho luồng thành công và lỗi một phần (TV3).
- Quá trình thêm Notification: baseline, phiên bản sau, tệp/hàm/cấu hình đổi. Không bỏ phần triển khai P2P để chỉ mô tả Hub.

## Chương 5. Kiểm thử và so sánh — TV3 ghép, từng người cung cấp bằng chứng

- Môi trường, dữ liệu, cách reset và phương pháp thu bằng chứng; ma trận TC-01–10.
- Kết quả thật và sai khác so với kỳ vọng; bảng đối soát dữ liệu theo ID.
- Bảng quan hệ tích hợp thực tế: dự kiến P2P 2/3, Hub 3/4; kiểm chứng với code/log, tách công thức đủ cặp.
- So sánh phạm vi sửa khi thêm Notification, quản trị/log, coupling và chi phí tương đối.
- Lỗi Hub, Finance và nhận lặp: dữ liệu nào đã lưu, trạng thái nào còn thiếu, giới hạn phục hồi. Không khẳng định khởi động lại là tự đồng bộ.
- Nếu làm OPT01: thêm phương pháp, số lần đo, dữ liệu thô và giới hạn kết luận latency. Nếu không làm thì bỏ mục này, không bịa số.

## Chương 6. Kết luận, hạn chế và hướng cải tiến — TV3

- Kết luận bám số liệu demo; P2P ít quan hệ hơn trong luồng một nguồn, Hub tập trung trách nhiệm tích hợp.
- Hạn chế: HTTP đồng bộ, Hub đơn lẻ, chưa replay/rollback tự động, quy mô giả lập nhỏ.
- Hướng cải tiến có điều kiện: idempotency đầy đủ, replay có kiểm soát, hàng đợi/HA; không viết như tính năng đã triển khai.
- Nêu công cụ AI đã thực sự dùng và cách nhóm tự kiểm tra; không nhận công cụ chưa sử dụng.

## Phụ lục và kiểm tra trước nộp

- Hướng dẫn cài/chạy có thể dẫn README; Postman/environment; dữ liệu giả lập; link evidence, mã nguồn/cấu hình.
- Phân công và đóng góp thực tế, tài liệu tham khảo.
- Đủ bốn nhóm sản phẩm; ngày/hạn nộp đúng xác nhận giảng viên; PDF không cắt hình/bảng; các ID, cổng, payload, số liệu thống nhất.
- Không ghi trạng thái/ảnh/đường dẫn dự kiến như kết quả đã kiểm chứng. Nhóm tự xem lại toàn bộ giải pháp và trả lời được phần của nhau.

## Tiến độ viết và điều kiện chốt nội dung

Có thể viết phạm vi/lý thuyết/thiết kế, khung sequence và bảng mẫu song song với code, trong phạm vi Giờ chuẩn bị của từng việc. Chỉ hoàn thiện số liệu, nhận xét, sơ đồ cuối sau đầu vào nghiệm thu tương ứng. Chủ chương gửi phần đã kiểm chứng để TV3 ghép dần; không chờ mọi việc hoàn tất mới mở báo cáo.

Nếu trình bày cách tổ chức nhóm, dẫn kế hoạch ưu tiên/phụ thuộc và nêu rõ giả định khả dụng; không trộn kết quả mô phỏng lịch với số liệu thực nghiệm API/DB. Các ngày mục tiêu được giữ để đối chiếu xong sớm/trễ, không sửa lùi để che sai khác.

## Tệp nhận nội dung

Đã tạo sáu file khung trong chapters/ theo người phụ trách; TV1 gửi phần triển khai P2P qua contributions/p2p_implementation.md để TV2 ghép chương 4. TV3 tổng hợp BAO_CAO_CHU_DE_5.md sau review. Đây là khung, không phải báo cáo đã có kết quả; chỉ xuất PDF/DOCX khi có nội dung và kiểm tra trình bày.
