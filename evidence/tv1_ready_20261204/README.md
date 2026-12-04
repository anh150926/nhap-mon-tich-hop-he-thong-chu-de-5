# Rà soát TV1 ngày 04/12/2026

Suite local đạt **250 test**, không lỗi hoặc bỏ qua: [JUnit](local_suite.xml). Bảy ca HTTP chạy riêng bằng `--skip-pytest`, không cộng lại thành một suite: [run](http/run.json). Có P2P3, Hub3, P2P4, Hub4, Finance-down/P2P4, Hub-down/baseline và LMS-down/Hub baseline; từng receipt giữ request/response, dữ liệu, cleanup và đóng cổng. Không thay FAILH/TC-05/07 Hub4 của TV2.

[Báo cáo đối chiếu](review.json) kiểm source hash, JUnit, bảy receipt và đồng bộ Excel/CSV/Markdown. Các ngày chốt cũ giữ nguyên; chỉ bổ sung CMP01 Hoàn thành theo review thật 03/12.

Kết quả kiểm tra ZIP trong venv mới nằm ngoài snapshot source, tại `../NOP_BAI/CHU_DE_05_TV1_20261204/02_KIEM_TRA_GOI/verification.json` tính từ thư mục dự án. ZIP là DRAFT, chưa phải nghiệm thu PACK01 hoặc báo cáo cuối. Một máy không thay M05 toàn nhóm. Agent chuẩn bị thư mục; TV1 tự nộp.

Báo cáo Word TV1: đã kiểm toàn bộ **17 trang**, font Times New Roman, nội dung và bảng cỡ 13; 138 ô bảng trắng/chữ đen, mục lục cập nhật, đủ lời mở đầu/4 nguồn tham khảo thực tế/phụ lục. [Kết quả kiểm định dạng](report_format.json). PDF dùng nội bộ để kiểm trang; bản bàn giao là DOCX, không phải FINAL01 đã nghiệm thu.
