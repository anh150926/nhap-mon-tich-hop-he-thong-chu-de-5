# Rà soát và đồng bộ lại phần TV1 ngày 04/12/2026

> Hồ sơ của lượt trước; giữ số liệu và kết luận theo thời điểm ghi nhận. Source đã có sửa lỗi tiếp sau, kết quả hiện hành là 280 test/bảy ca HTTP và bộ fixture bốn cấu hình. Xem [rà soát sâu mới nhất](RA_SOAT_SAU_TOAN_BO_20261204.md) và [trạng thái TV1 đến 08/12](TV1_DEN_0812.md); không dùng số test, hash hoặc danh sách chờ cũ bên dưới làm trạng thái hiện tại.

Thực hiện theo yêu cầu rà soát lại của TV1. Giữ hạn 08/12/2026 và quyền tự nộp của TV1. Phân công, trạng thái và ngày mục tiêu trong kế hoạch không đổi trong lượt này.

## Những điểm đã sửa

| Điểm lệch | Cập nhật |
|---|---|
| Trang ghép nối/bản thảo chương 4/đề cương còn ghi CMP01 chưa xong | Đồng bộ theo review bốn cấu hình đã có; REP02/REP03/FINAL01 vẫn chờ đúng chủ trì |
| Bảng diff còn ghi EXTP chờ review, không khớp trạng thái đã chốt | Ghi chốt kỹ thuật theo hồ sơ; không ghi thay TV3 đã chạy hoặc ký |
| Ma trận test còn dẫn hồ sơ cũ như kết quả hiện hành | Cập nhật 04/12, ghi rõ 250 test/bảy ca HTTP và phân biệt các kết quả lịch sử |
| Hồ sơ ngày 01–03/12 dễ bị đọc thành danh sách việc hiện tại | Thêm chỉ dẫn lịch sử ở đầu tài liệu, giữ nguyên nội dung và bằng chứng gốc |
| Bản thảo ghi timeout 8 giây như cận thời gian tuyệt đối | Làm rõ connect/read timeout và giữ đúng giới hạn đã nêu trong code/contract |
| Mô tả client Hub tự cập nhật DB Academic | Sửa đúng ranh giới: client trả kết quả; Academic app/repository lưu dữ liệu |
| Công cụ dựng báo cáo chỉ khai báo một dependency | Ghi đủ python-docx, Pillow và font Times New Roman trên Windows; không thêm vào requirements backend |

## Đối chiếu trước khi tạo lại gói

- Cả 40 dòng Excel/CSV/Markdown khớp; 101 công thức giữ nguyên. Tổng 27 việc Hoàn thành, trong đó TV1 xong 10/12 việc chủ trì và 7/9 review.
- Rà tất cả liên kết nội bộ của tài liệu Markdown trong các thư mục source; không dùng riêng checklist nhỏ của lượt trước.
- Bản Word giữ đúng SHA-256 của bản đã xem đủ 17 trang: Times New Roman 13, 138 ô bảng trắng/chữ đen, có lời mở đầu/mục lục/tài liệu tham khảo/phụ lục; không có AI trong danh mục tham khảo.
- Nguồn runtime hiện tại khớp nguồn của lượt venv mới đạt 250 test/bảy ca HTTP trước đó. Các sửa lần này thuộc mô tả và đồng bộ tài liệu; không nhận đã làm thêm FAILH/REP02/REP03 hoặc việc của thành viên khác.

[Kết quả đối chiếu source](../evidence/tv1_sync_reaudit_20261204/source_review.json). Gói bàn giao được tạo và kiểm lại sau khi cập nhật; kết quả gói mới ở `../NOP_BAI/CHU_DE_05_TV1_20261204/02_KIEM_TRA_GOI/verification.json` tính từ thư mục dự án. Biên bản sau cùng là `RA_SOAT_DONG_BO.json` trong thư mục bàn giao, đối chiếu toàn bộ tệp giữa source, ZIP và bản giải nén.

PACK01/SUB01 và phần nhóm tiếp tục chờ đúng đầu vào. Không có thao tác nộp bài hoặc tự commit/push trong lượt rà soát này.
