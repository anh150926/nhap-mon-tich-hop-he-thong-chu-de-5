# Bằng chứng kiểm thử

Mỗi bộ bằng chứng ghi đúng ngày, môi trường, source/hash và phương thức kiểm tra. Giữ nguyên JSON/TXT/JUnit/ZIP/patch gốc; thêm lượt mới vào thư mục mới, không sửa kết quả cũ để khớp số test hiện tại.

| Phạm vi | Trạng thái / Nơi đọc |
|---|---|
| P2P baseline | [TC-01](TC-01/case.md), [TC-09/P2P](TC-09/p2p/case.md); snapshot trước EXTP ở baseline_3app/p2p |
| Hub baseline | [TC-02](TC-02/case.md), [TC-09/Hub](TC-09/hub/case.md); snapshot trước EXTH ở baseline_3app/hub/20261202_merged |
| P2P Notification/lỗi Finance | [TC-03](TC-03/case.md), [TC-06](TC-06/case.md), p2p_extension và tv1_final_review |
| Nhận lặp tại ba đích | [TC-08](TC-08/run.json); TestClient trong tiến trình |
| Đồng bộ 03/12 | [Regression sau đồng bộ](project_sync_20261203/verification/run.json); không chạy lại Newman hoặc cài venv mới |
| Rà soát TV1 | tv1_review_20261202/verification: 193 test, sáu ca HTTP, kiểm tra đóng cổng |
| Cài sạch phần TV1 | [TC-10/TV1](TC-10/TV1/case.md), tv1_until_0612_20261202; một máy/môi trường, chưa thay M05 toàn nhóm |
| Hub mở rộng/lỗi bốn app | TC-04/EXTH đã đạt; TC-05/07/FAILH tiếp tục chờ TV2 |
| CMP01 | [Review bốn cấu hình](cmp01_review_20261203/review.json), đã đồng bộ kế hoạch 04/12 |
| Rà soát 04/12 | [Hồ sơ TV1](tv1_ready_20261204/README.md); kết quả gói giải nén nằm trong thư mục bàn giao ngoài source |
| Rà soát sâu sau sửa lỗi | [280 test + 7 ca HTTP](deep_source_review_20261204/README.md), kiểm toàn bộ fixture trên bốn cấu hình; nguồn hiện tại đã thay đổi so với lượt 250 test trước |
| Gói cuối | final_run giữ cho PACK01; chưa coi bản nháp là nghiệm thu/nộp |

Các thư mục e2e00_smoke, diagnostics và integration_review là lịch sử các lượt kiểm tra; không ghép số liệu của các lượt thành một kết quả. `case.md` hiện hành là trang dẫn, còn metadata trong bộ chạy gốc phản ánh thời điểm tạo.

Log runtime bị ignore; bằng chứng được chọn dùng TXT/JSON/ảnh. Template cho ca mới ở [templates/case.template.md](templates/case.template.md). Phân công và kết quả tổng hợp xem [ma trận test](../docs/TEST_MATRIX.md).
