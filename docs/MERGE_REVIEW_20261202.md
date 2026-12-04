# Ghép nhánh và sửa lỗi develop — 02/12/2026

> Hồ sơ của lượt trước; giữ số liệu và kết luận theo thời điểm ghi nhận. Source đã có sửa lỗi tiếp sau, kết quả hiện hành là 280 test/bảy ca HTTP và bộ fixture bốn cấu hình. Xem [rà soát sâu mới nhất](RA_SOAT_SAU_TOAN_BO_20261204.md) và [trạng thái TV1 đến 08/12](TV1_DEN_0812.md); không dùng số test, hash hoặc danh sách chờ cũ bên dưới làm trạng thái hiện tại.

> Cập nhật đồng bộ 03/12: [PR #22](https://github.com/anh150926/nhap-mon-tich-hop-he-thong-chu-de-5/pull/22) đã đưa EXTH/Notification qua Hub vào develop. TV1 review kỹ thuật đạt: 184 test trên nhánh, smoke Hub4 1/1 và 232 test trên bản ghép với phần TV1. Các đoạn có ngày/lượt chạy trước bên dưới được giữ làm lịch sử; EXTH không còn là đầu vào thiếu. CMP01, FAILH, báo cáo cuối và kiểm tra toàn nhóm vẫn cần hoàn thiện. [Bằng chứng](../evidence/github_sync_20261203/run.json).

> Cập nhật chốt kỹ thuật theo chỉ đạo người dùng: [CHOT_KY_THUAT_TV1.md](CHOT_KY_THUAT_TV1.md). Các xác nhận hành chính/chữ ký không còn là cổng chặn; các phần thiếu code/bằng chứng như EXTH/CMP01 vẫn chưa được ghi đạt.

Phạm vi được yêu cầu: phân tích các nhánh còn thiếu, sửa lỗi/xung đột, ghép vào develop trên GitHub và cập nhật checkout local. Nền bắt đầu là `4903930`. Không thay lịch, công sức, phân công hoặc tự ký reviewer trong Implementation Plan; kết quả kỹ thuật dưới đây không thay nghiệm thu toàn bộ bài tập lớn.

## 1. Phân tích từng nhánh

| Nhánh / commit đầu vào | Phần được đưa vào | Quyết định tích hợp |
|---|---|---|
| feat/fin01-finance-service / d3116ba | Replay hóa đơn và đóng kết nối SQLite | Giữ kiểm tra event/registration trước price_lookup trong transaction; giá hiện tại không làm hỏng replay hóa đơn cũ. |
| feat/run01-cluster-scripts / 704fb54 | Dừng tiến trình Windows, reset và UTF-8 | Hợp nhất tiếp với API runtime/cổng riêng của E2E00; kiểm tra PID chính xác bằng CSV, giữ metadata nếu dừng chưa xác nhận. |
| feat/tv2-e2eh-baseline / fe3f81d | Sáu ca HTTP Hub thật và evidence TC-02/09-Hub | Giữ riêng baseline Hub trước EXTH và kiểm tra lại trên code đã ghép. |
| docs/tv2-postman-readme / a3158b6 | Collection/environment Hub baseline và README | Ghép cùng baseline; chạy Newman thực tế trên cụm riêng. |
| docs/tv2-qa01-rep02 / d45e353 | QA, chương 3–4 và sơ đồ Hub | Sửa payload Notification, dữ liệu Finance, trạng thái bằng chứng và phân biệt thiết kế EXTH với code đã chạy. SVG/PNG/Mermaid cùng cập nhật. |
| test/e2e00-test-framework / cb72d3f | Fixture, scenario runner và smoke | Giải quyết xung đột runner/reset/conftest/README, giữ fixture cũ và mới. Dọn cả startup thất bại, ghi UTF-8 và dùng ID phản hồi thật. |
| test/dup01-idempotency / 1cefb77 | Chống lặp cả ba dịch vụ và bộ kiểm tra API | Nhánh đã chứa Finance và E2E00. Giữ schema Notification/created_at hiện có, thêm kiểm tra registration_id trong transaction và đóng kết nối; giữ cả test cũ lẫn test đồng thời mới. |
| feat/lms-service / 38b4df2 | Phiên bản LMS cũ | Không ghép bản add/add đã được thay bởi feat/lms-service-v2 (95c9aa2) và bản sửa 7c86a1e đã có trên develop. |

## 2. Lỗi được sửa thêm khi ghép

1. E2E00 từng tự sinh event_id/registration_id không liên quan đăng ký: smoke nay ghi ID trả về từ Academic và kiểm tra các đích bật thành công.
2. Teardown kiểm tra cổng đã đóng, copy log trước reset, chạy reset sau stop và xác nhận không còn DB/runner record. Startup thất bại vẫn dọn nếu có metadata. Các subprocess đọc/ghi UTF-8 trong đường dẫn có dấu.
3. Runner hỗ trợ P2P bốn app đã có EXTP, không từ chối tất cả profile 4app. Hub bốn app chưa có route Notification nên vẫn từ chối rõ ràng; không âm thầm chạy ba đích/đánh dấu EXTH đạt.
4. tasklist CSV so khớp đúng cột PID, không dùng phép tìm chuỗi có thể nhầm PID con số gần giống. Khi shutdown chưa xác nhận, metadata vẫn còn để xử lý lại.
5. Notification giữ API/schema và dữ liệu cũ (`payload_key`, `created_at`), không thay nguyên bảng bằng `payload_canonical` của nhánh DUP01. Kiểm tra registration_id cùng transaction BEGIN IMMEDIATE chặn event khác dùng lại cùng đăng ký, kể cả chạy đồng thời; không làm mất các test cũ khi giải quyết xung đột.
6. DUP01 mỗi lượt ghi thư mục mới; `--output` từ chối thư mục không rỗng để giữ evidence gốc. Ghi rõ transport là TestClient trong tiến trình, không nhận là nhiều server/port.
7. QA/REP02: Notification nhận recipient/channel/content/hai ID; semester nằm trong content. Finance lưu invoices trong SQLite và đọc đơn giá từ seed JSON; TC-07 bốn app kỳ vọng ba deliveries, còn chờ EXTH. Kết quả P2P và Hub baseline đã có không còn bị ghi chung “Chưa chạy”.

## 3. Kiểm chứng thực tế

- Toàn bộ suite: **180 passed**, không failure/error/skip; một cảnh báo deprecation có sẵn của Starlette TestClient/httpx. [JUnit](../evidence/merge_review_20261202/full_suite.xml).
- Regression/lifecycle: **6 passed**, gồm PID, metadata, giới hạn reset, cổng bận và smoke thực tế. [JUnit](../evidence/merge_review_20261202/lifecycle.xml).
- Scenario độc lập: P2P 3-app, Hub 3-app, P2P 4-app đều 201/SUCCESS; ports_closed/databases_removed/runner_record_removed đều true. [Evidence](../evidence/merge_review_20261202/scenarios/).
- DUP01: LMS/Finance/Notification đều 201 mới, 200 replay, 409 xung đột nội dung và registration; mỗi DB giữ đúng một bản ghi. [run.json](../evidence/merge_review_20261202/dup01/run.json).
- Newman: **50/50 request/assertion đạt**: Hub baseline 12/12, P2P baseline 20/20, EXTP 10/10, FAILP 8/8. [run.json](../evidence/merge_review_20261202/newman/run.json); JSON/TXT riêng từng folder giữ response/assertion, hash nguồn và trạng thái dọn cụm.
- Môi trường thực tế: Windows, Python 3.12.6; [phiên bản dependencies](../evidence/merge_review_20261202/environment.json). Không đổi requirements theo phỏng đoán hoặc nhận là cài sạch ba máy.

## 4. Hồ sơ chốt đến 03/12

[Checklist nghiệm thu](NGHIEM_THU_DEN_0312.md) cập nhật DOC01, baseline Hub 78716ca và đồng bộ tiến độ; xác nhận của thành viên vẫn còn chờ. Không đổi kết quả test/code của lần merge.

## 5. Phần còn lại của bài tập lớn

EXTH (Hub thêm Notification), FAILH/TC-04/05/07 chính thức, CMP01, ENV01/GUIDE01/cài sạch TC-10, ghép báo cáo cuối và nộp bài vẫn cần thực hiện/duyệt theo kế hoạch. Các thay đổi này hoàn tất việc ghép các nhánh hiện có; không tự mở rộng phạm vi thành nghiệm thu các đầu việc chưa có code/evidence.

Biên bản ngày 01/12 và bằng chứng gốc của các thành viên được giữ làm lịch sử. Chỉ nhánh LMS cũ không nhập; mọi nhánh chức năng hiện có còn lại được nối lịch sử qua merge commit, không dùng squash làm mất nguồn đóng góp.
