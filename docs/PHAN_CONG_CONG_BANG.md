# Phân công theo công sức và trách nhiệm bàn giao

## 1. Nguyên tắc

Nhóm có TV1 (nhóm trưởng), TV2 và TV3. Cân bằng theo giờ ước tính, độ phức tạp, phụ thuộc và công việc điều phối; không buộc mỗi người có cùng số đầu việc. Mỗi thành viên đều có phần code, kiểm thử, thu bằng chứng và báo cáo; mọi người cần giải thích được toàn bộ demo.

Giờ chi tiết và tổng hợp lấy từ `plan/IMPLEMENTATION_PLAN.xlsx`, không ghi lặp con số cố định tại đây. Giờ là ước lượng, chưa phải công sức thực tế. Dòng ALL tính cho mỗi thành viên. Phần P2 tách khỏi tải cơ sở, rà soát lại tải sau M03; chênh lệch lớn thì chia lại việc còn lại trước khi bắt đầu, không sửa lùi tác giả đã làm.

## 2. Quyền sở hữu và sản phẩm bàn giao

| Mảng | TV1 | TV2 | TV3 |
|---|---|---|---|
| Thiết kế/khởi tạo | Xác nhận chủ đề/repo; config và HTTP client tối thiểu | Chủ trì review API contract; chốt phiên bản môi trường sau khi chạy thật | Dữ liệu giả lập, ma trận test, đề cương và khung Postman |
| Ứng dụng | Academic và quy tắc đăng ký | LMS | Finance tự tính học phí; Notification giả lập |
| Tích hợp | P2P client; Academic Hub client; mở rộng Notification phía P2P | Hub API/router/routes/transformers; mở rộng Notification phía Hub | Module Hub logger qua interface; script đối soát |
| Kiểm thử | Unit Academic/client; TC-01, TC-03, TC-06 và TC-09 phía P2P | Unit LMS/router/mapper; TC-02, TC-04, TC-05, TC-07 và TC-09 phía Hub | Unit Finance/Notification/logger; khung E2E; TC-08; tổng hợp kết quả |
| Tài liệu | Sơ đồ P2P, chương 1–2; cung cấp phần triển khai P2P cho chương 4 | Sơ đồ Hub, chương 3–4; câu hỏi bảo vệ | Sequence diagram, chương 5–6; tổng hợp README và báo cáo |
| Chốt nộp | Đóng gói/chạy bản giải nén; nộp khi nhóm xác nhận | Review gói và môi trường | Review xác nhận nộp và bằng chứng |

TV1 không còn đồng thời gánh cả P2P Core lẫn Hub Core. TV3 không phải viết toàn bộ E2E thay hai bạn. README do TV3 ghép nhưng TV1/TV2 phải cung cấp lệnh chạy và kết quả thật của module mình.

## 3. Ranh giới tệp để tránh xung đột

- TV1 sửa `services/academic/` và `common/`; TV2 review Academic Hub Client theo contract.
- TV2 sửa `hub/app.py`, `hub/router.py`, `hub/routes.json`, `hub/transformers.py` và `services/lms/`.
- TV3 sửa `hub/logger.py`, `services/finance/`, `services/notification/`, script và fixture dùng chung.
- Interface logger dự thảo: `record_delivery(event_id, target, status, http_status, error, duration_ms)` và truy vấn theo `event_id`. Chốt ở API01 trước khi hai người code Hub.
- TV1 viết `tests/test_e2e_p2p.py`; TV2 viết `tests/test_e2e_hub.py`; TV3 viết `tests/conftest.py`, `tests/test_idempotency.py` và khung chạy. Thay fixture dùng chung phải báo hai người dùng fixture.
- TV3 ghép báo cáo; TV1/TV2 gửi phần nội dung riêng, không sửa đồng thời cùng một bản báo cáo tổng.

## 4. Review và nghiệm thu

Người ở cột **Kiểm tra chéo** chạy thử hoặc đối chiếu bằng chứng trước khi nhận bàn giao. Chủ trì tự sửa lỗi module mình. Reviewer không tự thay đổi API của module khác; thay contract phải có các bên liên quan xác nhận.

Một việc hoàn thành khi có đủ sản phẩm ở đường dẫn, đạt điều kiện nghiệm thu, có bằng chứng và reviewer xác nhận. Trạng thái `Bị chặn` phải kèm mã việc chặn/lý do và người giải quyết. Không dùng số dòng code hoặc số việc High làm thước đo công bằng duy nhất.

Các mốc ALL: M01 chốt thiết kế; M02 ứng dụng độc lập; M03 hai baseline ba app; M04 mở rộng; M05 cài sạch; M06 chốt bản nộp/tập bảo vệ. Nhóm trưởng điều phối nhưng không làm thay phần nghiệm thu của cả nhóm.

## 5. Chạy chéo và bảo vệ

- Ngày 05/12: README đủ lệnh thật trước khi chạy chéo.
- Ngày 06/12: TV1 cài theo README TV3 tổng hợp; TV2 kiểm tra P2P; TV3 kiểm tra Hub và lỗi SPOF. Mỗi người sau đó chạy cả hai kiến trúc trên máy mình và lưu checklist. Nếu không thử được ba máy, ghi đúng giới hạn thực tế.
- Ngày 07/12: mỗi người giải thích code của hai bạn, bảng kết nối, phần thay đổi khi thêm Notification và trạng thái dữ liệu khi lỗi.
- Ngày 08/12: dự phòng/nộp theo hạn đã xác nhận; không để đến ngày này mới ghép báo cáo lần đầu.

Không yêu cầu xây thêm HA/broker hoặc giao dịch phân tán để chia đều việc. Nếu chậm, bỏ OPT01 trước; giữ đầy đủ yêu cầu đề, hai kiến trúc, mở rộng, lỗi Hub và bốn nhóm sản phẩm nộp.

## 6. Trạng thái và giới hạn của bản kế hoạch

Ngày điều chỉnh 29/11/2026. Giữ trạng thái `Đang xử lý` của ADM01 từ bản cũ; chưa có bằng chứng để kết luận đăng ký đã hoàn thành. Các việc còn lại chưa được đánh dấu xong chỉ vì đã có dự thảo tài liệu. Mốc 08/12 là nội bộ, chờ xác minh với giảng viên.

Lần cập nhật tài liệu này không tạo commit, tag, push hoặc thực hiện nộp bài. Các hành động đó do người dùng/nhóm chủ động quyết định.
