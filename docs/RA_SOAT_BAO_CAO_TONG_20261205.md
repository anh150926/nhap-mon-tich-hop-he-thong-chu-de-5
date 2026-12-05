# Rà soát báo cáo tổng nhóm 16 ngày 05/12/2026

Bản hiện hành: report/BAO_CAO_TONG_NHOM16_CHUDE05.docx và .pdf, cùng nguồn nội dung .md. Hạn nộp do TV1 xác nhận cùng ảnh Google Form: **20h00 ngày 07/12/2026, giờ Việt Nam**, thay lịch 08/12 trước đây. Đây là bản chuẩn bị nộp, chưa có hành động gửi biểu mẫu.

## Nội dung được chỉnh

- Rà soát lời mở đầu và sáu chương theo văn phong sinh viên nghiên cứu, khách quan; loại đại từ ngôi thứ nhất, câu chỉ dẫn người biên soạn và cách diễn đạt giống biên bản kiểm toán. Thống nhất thuật ngữ trong phần diễn giải; giữ nguyên tên trường, API, lệnh và đường dẫn kỹ thuật.
- Rút Chương 2 về nền tảng phục vụ thiết kế, gồm EAI, P2P/Hub, mức phụ thuộc, ánh xạ/định tuyến, cách đếm quan hệ và kết quả từng phần. Phân biệt nội dung đã triển khai với hướng phát triển.
- Bổ sung sản phẩm tại Mục 1.3, bảng thành phần mã tại Mục 4.1, một giao dịch thực tế đầy đủ tại Mục 4.11 và các vấn đề đã xử lý tại Mục 4.12.
- Bổ sung bảng kết quả đối soát bốn cấu hình tại Mục 5.3. Với đầu vào SV001–THHT01–2026-1, mỗi cấu hình tạo một đăng ký, một ghi danh và hóa đơn 1.500.000 đồng; hai cấu hình mở rộng có thêm thông báo SIMULATED. Hub ba/bốn ứng dụng có hai/ba bản ghi gửi tới đích.
- Viết lại kết luận từ sản phẩm và kết quả. Giữ đúng phạm vi: dữ liệu giả lập, HTTP đồng bộ, chưa tự gửi bù hoặc hoàn tác xuyên dịch vụ. Đóng góp nhóm trình bày theo kế hoạch sản phẩm đã có.

## Hình thức và kiểm tra

Bản cuối có **48 trang vật lý**: bìa, 5 trang đầu đánh số La Mã và 42 trang đánh số Ả Rập. Sáu chương chính chiếm 37 trang; Chương 2 có 7 trang, các Chương 3–5 về thiết kế, triển khai và thực nghiệm có 25 trang. Có 7 hình, 23 bảng kể cả danh mục chữ viết tắt, 22 nguồn tham khảo và ba trường mục lục/danh mục đã cập nhật.

Giữ A4, Times New Roman 13, chữ đen, bảng nền trắng, tiêu đề chương 16 và mục 14 theo quy cách đã xác nhận. Bìa giữ khung và logo có sẵn, đủ họ tên/mã sinh viên của ba thành viên. Cải thiện đường kẻ bảng, ngắt dòng định danh dài, giữ bảng cổng trên một trang và xử lý trang gần trống cuối chương triển khai.

Xuất PDF bằng Microsoft Word 16.0; dùng bộ rasterizer render_docx.py đi kèm kỹ năng tài liệu để dựng ảnh từ đúng PDF này sau khi xác định môi trường không có LibreOffice. Đã xem đủ 48 ảnh trang ở 120 dpi. Kiểm tra tự động đạt: sáu chương, đủ nguồn/hình, ba mục lục, phông Times New Roman, không có ký tự tràn vùng văn bản, không còn nhãn chờ biên soạn hoặc lỗi tham chiếu.

Ví dụ JSON trong báo cáo khớp sự kiện đã lưu trong CMP01 Hub bốn ứng dụng. Đối soát số dòng, học phí và ID cho đủ bốn cấu hình dựa trên run.json gốc. Số 282 ca kiểm thử được kiểm tra lại với JUnit của lượt hồi quy bản hợp nhất 798cc5e; không chạy lại bộ ứng dụng cho thay đổi chỉ liên quan tài liệu. Hồ sơ ngày chạy và môi trường gốc được giữ nguyên.

Kết quả và SHA-256: [report_validation.json](../evidence/bao_cao_tong_20261205/report_validation.json). Các bản trước khi chỉnh được lưu trong tmp/bao_cao_tong_review_20261205/before ngoài mã nguồn.

## Đồng bộ bàn giao

Word/PDF hiện hành được sao chép sang D:/Thực hành tích hợp hệ thống/NOP_BAI/BAO_CAO_TONG_NHOM16/. Gói NHOM16_RIPT1305_BAO_CAO_TONG.zip chỉ chứa hai định dạng này; kiểm tra giải nén và SHA-256 khớp bản chuẩn, nhỏ hơn 100 MB.

Đã cập nhật README, quy cách, phân tích yêu cầu, phân tích slide và hướng dẫn nộp theo hạn mới. Các kế hoạch/hồ sơ chạy trước đó giữ ngày gốc để truy vết. [Hướng dẫn điền biểu mẫu và chọn định dạng](HUONG_DAN_NOP_BAO_CAO_TONG.md) ghi rõ khác biệt giữa mô tả cho phép ZIP và bộ lọc PDF/document hiển thị trong ảnh.
