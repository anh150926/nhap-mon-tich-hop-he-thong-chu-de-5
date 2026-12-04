# Kiểm chứng sau rà soát sâu 04/12/2026

[Phát hiện, sửa lỗi và phần còn chờ](../../docs/RA_SOAT_SAU_TOAN_BO_20261204.md).

- Trước sửa: [25 biến thể lỗi/1 đạt](before.xml); regression unit/mock/fixture.
- Sau sửa: [116 test tập trung đạt](focused_after.xml), là tập con suite.
- Suite đầy đủ: [280 test, 7 ca HTTP đạt](verification/run.json); [JUnit](verification/full_suite.xml). Source hash không đổi trong lượt kiểm.
- Kiểm toàn bộ fixture ở bốn cấu hình: [20 hợp lệ, 24 lỗi, 4 trùng đều đúng](all_seed_http/summary.json), HTTP thật; cleanup/cổng đóng. Không cộng request này vào số pytest.
- [Định dạng Word sau cập nhật bìa theo mẫu TV1](../report_cover_update_20261204/report_format.json). Tệp report_format.json và source_review.json trong thư mục rà soát sâu này ghi hash báo cáo trước lần đổi bìa; giữ nguyên làm lịch sử. Runtime không đổi, bằng chứng 280 test/bảy ca HTTP được đối chiếu lại hash nguồn, không chạy lại chỉ vì sửa bìa.

Harness bổ sung: `python evidence/deep_source_review_20261204/http_all_seed.py --output evidence/new_all_seed_run`; dùng thư mục output mới, không ghi đè bằng chứng cũ. Kết quả đúng ZIP giải nén trong venv mới đã chuyển vào [NOP_BAI/02_KIEM_TRA_GOI](../../NOP_BAI/02_KIEM_TRA_GOI/) ngay trong project theo yêu cầu TV1. ZIP giữ nguyên SHA-256; đường dẫn trong log gốc phản ánh vị trí khi kiểm.

Một máy không thay M05 toàn nhóm; ca lỗi Hub baseline không thay FAILH Hub4. FINAL01/QA01/PACK01/SUB01 chưa được xác nhận hoàn tất. Hồ sơ cũ được giữ nguyên làm lịch sử.
