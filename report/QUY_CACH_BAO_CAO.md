# Quy cách báo cáo theo yêu cầu TV1 ngày 04/12/2026

Áp dụng thống nhất cho báo cáo tổng nhóm 16 và các phần ghép từ FINAL01. Bản hiện hành là BAO_CAO_TONG_NHOM16_CHUDE05.docx/PDF; cập nhật danh sách thành viên ngày 05/12/2026 theo thông tin TV1 cung cấp.

| Thành phần | Quy cách |
|---|---|
| Nội dung, bảng, chú thích, mục lục, tài liệu tham khảo và phụ lục | Times New Roman, cỡ 13, chữ đen |
| Tên báo cáo trên bìa | Times New Roman, 24, đậm, chữ đen; bố cục theo mẫu TV1 cung cấp |
| Tiêu đề chương | Times New Roman, 16, đậm, chữ đen |
| Tiêu đề mục | Times New Roman, 14, đậm, chữ đen |
| Tiểu mục | Times New Roman, 13, đậm, chữ đen |
| Mọi ô bảng, kể cả hàng tiêu đề | Nền trắng, chữ đen; hàng tiêu đề đậm, không tô màu hoặc xen kẽ nền |
| Cấu trúc | Bìa, lời mở đầu, mục lục, sáu chương theo phân công, tài liệu tham khảo, phụ lục |
| Mục lục | Dùng Heading 1/2 và trường TOC thật; cập nhật toàn bộ sau khi ghép/sửa phân trang |
| Tài liệu tham khảo | Nguồn đã đọc, rõ tác giả/tổ chức, tên tài liệu, URL và ngày truy cập; đánh số khớp trích dẫn. Không đưa AI/ChatGPT vào danh mục nguồn tham khảo |
| Phụ lục | Payload giả lập, lệnh chạy/tái lập và đường dẫn bằng chứng; không bịa kết quả chưa có |

Mặc định bản bàn giao: A4, lề trái 2,5 cm, phải 2 cm, trên/dưới 2 cm; giãn dòng nội dung 1,3, bảng 1,1, giữ cỡ 13 khi bảng dài bằng cách điều chỉnh cột/ngắt dòng. Nếu giảng viên có mẫu riêng thì áp dụng mẫu đó.

`BAO_CAO_CHU_DE_5_TV1_DRAFT.docx` là bản Word có nội dung TV1 và phần chờ TV2/TV3 được ghi rõ; không phải PDF cuối của FINAL01. `build_tv1_report.py` tái dựng trên Windows bằng python-docx, Pillow và font Times New Roman ở C:/Windows/Fonts. Dùng môi trường soạn tài liệu riêng, không thêm các thư viện này vào requirements chạy backend.

Sau tái dựng: cập nhật Fields/TOC trong Word, xuất PDF kiểm tra tất cả trang; không thu nhỏ bảng dưới cỡ 13 để ép vừa trang. Mở rộng bảng sang trang sau với hàng tiêu đề lặp; không cắt chữ hoặc giấu phần chưa hoàn thiện.

Khi nhận đủ phần nhóm, TV3 dùng cùng style để ghép bản cuối, cập nhật tên thành viên theo thông tin thật, số trang/mục lục/nguồn và phụ lục. Việc không dùng AI làm tài liệu tham khảo không thay yêu cầu mô tả trung thực công cụ hỗ trợ nếu giảng viên yêu cầu.

Bìa theo mẫu ngày 04/12: Học viện Công nghệ Bưu chính Viễn thông – Viện Khoa học Kỹ thuật Bưu điện; hai logo PTIT/RIPT, logo RIPT xanh đậm có chữ RIPT bên dưới; khung đôi và hoa văn góc chỉ ở bìa. Giảng viên: **TS. Nguyễn Huy Trung**; lớp **RIPT1305-20261-02**; **nhóm 16, chủ đề 5**. Danh sách xác nhận ngày 05/12: Nguyễn Lê Anh — B24DCCC020; Nguyễn Quang Hoàng — B24DCCC127; Nguyễn Khánh Toàn — B24DCCC261. Các logo giữ nguyên ảnh gốc và tỷ lệ; nguồn ở assets/SOURCES.md.
