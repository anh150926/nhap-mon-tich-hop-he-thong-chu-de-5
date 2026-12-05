# Báo cáo tổng nhóm 16

Bản nộp chung được rà soát ngày 05/12/2026: [Word](BAO_CAO_TONG_NHOM16_CHUDE05.docx), [PDF](BAO_CAO_TONG_NHOM16_CHUDE05.pdf), [nguồn nội dung](BAO_CAO_TONG_NHOM16_CHUDE05.md). Bìa ghi đúng ba thành viên Nguyễn Lê Anh, Nguyễn Quang Hoàng, Nguyễn Khánh Toàn và mã sinh viên do TV1 cung cấp. Hạn nộp **20h00 ngày 07/12/2026** qua Google Form; xem [hướng dẫn nộp](../docs/HUONG_DAN_NOP_BAO_CAO_TONG.md).

Báo cáo gồm sáu chương. Lý thuyết tập trung vào những khái niệm cần để giải thích thiết kế; phần sản phẩm mô tả thành phần mã, bốn cấu hình, mở rộng Notification, một giao dịch thực tế và các vấn đề đã xử lý. Kết quả có đối soát dữ liệu bốn cấu hình, ca lỗi và phạm vi áp dụng nhận xét. Văn phong khách quan, hạn chế đại từ ngôi thứ nhất, thống nhất thuật ngữ. Không tạo báo cáo cá nhân trong lượt này.

[Phân tích slide và biên tập](../docs/PHAN_TICH_SLIDE_BAO_CAO_TONG_20261205.md), [kết quả hồi quy 282 ca kiểm thử](../evidence/bao_cao_tong_20261205/run.json), [kiểm tra bản báo cáo](../evidence/bao_cao_tong_20261205/report_validation.json). Bản Word và PDF được xuất từ cùng nguồn, cập nhật số trang mục lục/danh mục trước khi kiểm tra hình thức.

Tái dựng bằng build_group_report.py với môi trường tài liệu có python-docx/Pillow. build_group_diagrams.cjs dùng Node và Sharp để dựng các SVG/PNG. finalize_group_report.ps1 cập nhật trường trong Microsoft Word, áp khung bìa và xuất PDF. Các thư viện soạn tài liệu không thêm vào requirements ứng dụng. Giữ [quy cách trình bày](QUY_CACH_BAO_CAO.md), tài sản khung bìa, logo PTIT/RIPT có sẵn.

## Các bản nguồn trước đây

Các tệp TV1_DRAFT, FINAL_DRAFT, báo cáo ghép cũ và thư mục contributions được giữ để đối chiếu quá trình biên soạn; không chọn thay bản BAO_CAO_TONG_NHOM16_CHUDE05 khi nộp. Các ghi nhận review/M05/M06 trong hồ sơ lịch sử giữ theo thời điểm thực tế; việc có báo cáo tổng mới chưa tự xác nhận thao tác gửi bài hoặc buổi tự chạy của thành viên.

- [Bản nền TV1](BAO_CAO_CHU_DE_5_TV1_DRAFT.docx).
- [Bản ghép FINAL01 trước đây](BAO_CAO_CHU_DE_5_FINAL_DRAFT.docx).
- [Đề cương nguồn](DE_CUONG_BAO_CAO.md), [bảng kết nối đã đối soát](connection_counts.md).
- [Rà soát kỹ thuật ngày 04/12](../docs/RA_SOAT_SAU_TOAN_BO_20261204.md).
