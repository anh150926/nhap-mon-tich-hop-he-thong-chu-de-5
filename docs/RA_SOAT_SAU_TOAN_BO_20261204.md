# Rà soát sâu bài tập lớn ngày 04/12/2026

> Cập nhật sau đồng bộ Git 04/12: FAILH, ENV01, GUIDE01 và phần REP02 đã có sản phẩm được ghép. Xem [biên bản đồng bộ](GIT_SYNC_20261204.md) để đối chiếu; các danh sách chờ và kết quả trước lượt ghép bên dưới được giữ theo thời điểm ghi nhận.

Lượt này đọc đối chiếu yêu cầu, phân công, hợp đồng API, code dịch vụ/Hub/client/repository, runner/reset/đối soát, fixture/Postman, kiểm thử và báo cáo. Đã sửa các lỗi thực tế bên dưới; không chỉ cập nhật trạng thái. Hạn bàn giao là **08/12/2026**, TV1 tự nộp. Đây vẫn là bản DRAFT để nhận tiếp phần TV2/TV3.

## 1. Phát hiện và cách sửa

| Vấn đề | Ảnh hưởng trước sửa | Thay đổi |
|---|---|---|
| Hub nhận timeout NaN/Inf, cờ Notification sai, thiếu route Notification khi bật, hoặc route sau bị lỗi cấu trúc | Cấu hình sai có thể bị bỏ qua, không gọi đủ đích hoặc lỗi sau khi đã gửi đích đầu | Kiểm timeout hữu hạn/dương, cờ 0/1, route bắt buộc; kiểm toàn bộ cấu trúc route và URL trước dispatch tại hub/router.py |
| URL và BASE_URL được hiểu khác nhau giữa nguồn, Hub và đối soát | Mỗi thành phần có thể gọi một dịch vụ khác dù dùng cùng môi trường | Một bộ resolve_service_url tại common/config.py; báo lỗi alias xung đột/URL sai; Hub và compare cùng sử dụng |
| Context manager SQLite chỉ commit/rollback, không đóng connection logger | Kết nối giữ tài nguyên sau ghi/đọc log | Dùng contextlib.closing và transaction ở hub/logger.py; test chứng minh connection đã đóng |
| Bộ đối soát chỉ kiểm một phần payload/ID | Có thể kết luận matched khi tên/trạng thái LMS, currency/trạng thái Finance sai, thiếu ID bản ghi hoặc Academic trùng ID | Bổ sung kiểm nghiệp vụ, ID bản ghi, ID duy nhất ở nguồn/đích, envelope items; đường dẫn seed tương đối giải theo project root |
| Notification khởi tạo DB khi import module | Import để kiểm tra code có tác dụng phụ tạo DB | Khởi tạo DB trong lifespan startup của FastAPI; điều chỉnh TestClient để chạy đúng vòng đời ứng dụng |
| Fixture error_message lệch response Academic; test mapper dùng Hub log DB thật | Tài liệu dữ liệu sai và test có thể làm bẩn dữ liệu demo | Đồng bộ data/test_cases.json; fixture test logger dùng DB tạm và cấu hình riêng |
| Tài liệu QA còn ghi EXTH/TC-04 chưa chạy, CMP01 còn chờ | Kết luận báo cáo và câu trả lời bảo vệ lệch code/bằng chứng | Cập nhật đúng trạng thái; phân biệt Hub baseline với ca lỗi Hub4; app/repository cập nhật DB, hub_client trả delivery |

Giữ nguyên schema HTTP nghiệp vụ, hai ID, cách tính học phí tại Finance, không retry POST và không rollback phân tán. Không dùng sửa lỗi review để xác nhận thay phần FAILH/QA01 hoặc các chương báo cáo chưa bàn giao.

## 2. Bằng chứng kiểm tra

| Lượt kiểm tra | Kết quả | Giới hạn |
|---|---|---|
| Regression trước sửa | 25 biến thể test lỗi, 1 đạt | [before.xml](../evidence/deep_source_review_20261204/before.xml); unit/mock/fixture, không phải 25 lỗi nghiệp vụ độc lập hay E2E |
| Kiểm tra tập trung sau sửa | 116 test đạt | [focused_after.xml](../evidence/deep_source_review_20261204/focused_after.xml); là tập con suite, không cộng hai số |
| Suite đầy đủ và HTTP sau sửa | 280 test đạt, 0 failed/skipped; 7 ca HTTP đạt; source không đổi trong lượt chạy | [run.json](../evidence/deep_source_review_20261204/verification/run.json), [JUnit](../evidence/deep_source_review_20261204/verification/full_suite.xml) |
| Toàn bộ dữ liệu fixture qua HTTP thật | 20 đăng ký hợp lệ, 24 đầu vào lỗi, 4 yêu cầu trùng đều đúng; đối soát 5/5 mỗi cấu hình | [summary.json](../evidence/deep_source_review_20261204/all_seed_http/summary.json); bốn cụm độc lập, không mock HTTP, các tiến trình dừng/cổng đóng |
| Word bàn giao | Kiểm font, bảng, mục lục, tham khảo/phụ lục và mọi trang sau render; bìa theo mẫu TV1, nhóm 16 | [report_format.json](../evidence/report_cover_update_20261204/report_format.json); không thay FINAL01 của TV3 |
| ZIP giải nén trong venv mới | Kết quả của đúng ZIP đã chuyển vào thư mục NOP_BAI trong dự án | [verification.json](../NOP_BAI/02_KIEM_TRA_GOI/verification.json) |

Bảy ca HTTP gồm P2P3, Hub3, P2P4, Hub4, Finance dừng/P2P4, Hub dừng/baseline và LMS dừng/Hub baseline. Không dùng hai ca lỗi Hub baseline thay TC-05/07 Hub4. Lượt bổ sung dùng đủ 5 input hợp lệ và 6 input lỗi của fixture ở mỗi cấu hình; không cộng các request này vào 280 test pytest. Warning deprecation của Starlette TestClient được lưu nguyên; không có test thất bại vì warning.

Hồ sơ 250 test, 17 trang và hash cũ ở tv1_ready/tv1_sync_reaudit là lịch sử trước lần sửa code này. Không dùng hash cũ để chứng minh source hiện tại. Lượt ZIP mới lưu log pip check, phiên bản gói, JUnit, HTTP receipts và kiểm hash độc lập.

## 3. Phần còn thiếu đúng theo phân công

| Người | Đầu vào còn chờ | Điều kiện |
|---|---|---|
| TV2 | FAILH: TC-05/07 Hub4; ENV01; REP02; QA01 | Ca lỗi thật bốn app, môi trường chốt/tái lập, chương 3–4, bộ QA cuối |
| TV3 | GUIDE01; REP03; FINAL01 | Hướng dẫn hoàn chỉnh, chương 5–6/sequence/bảng tổng hợp, ghép báo cáo và PDF cuối |
| Cả nhóm | M04/M05/M06 | Chốt checklist tính năng, chạy chéo môi trường thật, luyện bảo vệ; không xác nhận người chưa thực hiện |
| TV1 | Review FINAL01/QA01, PACK01 và SUB01 | Nhận đủ đầu vào, kiểm gói cuối/PDF; TV1 tự nộp và lưu biên nhận thực tế |

TV1 đã hoàn thành 10/12 việc chủ trì và 7/9 review theo kế hoạch; phần độc lập đã bàn giao. Không thể gọi toàn bộ bài tập lớn đã hoàn thành khi còn những đầu vào trên. Không thay đổi trạng thái/ngày hoàn thành trong kế hoạch chỉ vì chạy lại test. Các bản Excel/CSV/Markdown vẫn phải khớp từng ô và giữ nguyên công thức.

## 4. Đồng bộ và sử dụng

Mở [hướng dẫn TV1](TV1_DEN_0812.md), [bảng chờ bàn giao](BAN_GIAO_CHO_TV2_TV3.md), [Word TV1](../report/BAO_CAO_CHU_DE_5_TV1_DRAFT.docx) và [quy cách báo cáo](../report/QUY_CACH_BAO_CAO.md). Nội dung/bảng Times New Roman 13, nền bảng trắng chữ đen; tiêu đề lớn hơn, có lời mở đầu, TOC thật, bốn nguồn tham khảo chuyên môn và phụ lục; không đưa AI vào danh mục tài liệu tham khảo.

Snapshot đã kiểm ở [NOP_BAI](../NOP_BAI/), nằm ngay trong dự án theo yêu cầu TV1. Đọc DOC_TRUOC_KHI_NOP.md; đối chiếu SHA256.txt và RA_SOAT_DONG_BO.json. Việc chuyển vị trí không thay đổi nội dung ZIP; các đường dẫn tuyệt đối trong log cũ là vị trí tại thời điểm kiểm. Làm tiếp ở project gốc, nhận phần nhóm rồi tạo gói mới theo [hướng dẫn đóng gói](CHUAN_BI_DONG_GOI_TV1.md). Không sửa trực tiếp ZIP đã kiểm. Chưa tự nộp, commit hoặc push.
