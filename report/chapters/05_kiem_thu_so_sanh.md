# Chương 5. Kiểm thử, bằng chứng và so sánh

Chủ trì: TV3 / REP03. Các case giữ metadata của lượt chạy gốc; không gộp các môi trường/commit khác nhau thành một lần chạy.

## 5.1. Môi trường và phương pháp

Sau lượt tích hợp Git ngày 04/12/2026, bản ghép đạt **282 test, 0 failed/error/skipped** trong venv mới từ requirements đã khóa; `pip check` đạt. Đây là kết quả của bản ghép hiện hành, có hai ca FAILH Hub4; xem [hồ sơ](../../evidence/git_sync_20261204/README.md) và [metadata/JUnit](../../evidence/git_sync_20261204/run.json). Các kết quả GUIDE01 và case dưới đây giữ nguyên số liệu của từng lượt trước đó.

Lượt GUIDE01 ngày 04/12/2026 chạy Windows, Python 3.12.6. Hồ sơ ghi nhận tạo venv mới, cài `requirements.txt` thành công và `pip check` không có dependency lỗi. Suite có **237 passed, 0 failed, 0 skipped** trong 165,75 giây; có một cảnh báo deprecation Starlette/TestClient nhưng không làm test lỗi. Hai test FAILH đạt trong 48,73 giây.

Bốn profile smoke đều đạt một test/profile: P2P 3-app 8,26 giây; Hub 3-app 10,94 giây; P2P 4-app 9,93 giây; Hub 4-app 14,07 giây. Đây là thời gian chạy test, không phải benchmark latency/tải. [Environment](../../evidence/GUIDE01_validation_20261204_1918/environment.txt), [suite/JUnit](../../evidence/GUIDE01_validation_20261204_1918/pytest-full.txt), [FAILH](../../evidence/GUIDE01_validation_20261204_1918/failh.txt), [smoke](../../evidence/GUIDE01_validation_20261204_1918/smoke-runner.txt).

DUP01/TC-08 đạt trên LMS, Finance và Notification bằng FastAPI TestClient cùng SQLite tạm: tạo mới 201; gửi cùng payload 200; hai kiểu xung đột 409; số bản ghi tăng 0→1 rồi không tăng sau replay/xung đột. Đây là kiểm tra route trong tiến trình, không phải E2E đa process/cổng mạng. [Run](../../evidence/GUIDE01_validation_20261204_1918/dup01.txt).

Suite 237 test gồm unit/API/tích hợp, không phải 237 giao dịch thật. Các case TC-01–09 có provenance riêng; smoke 04/12 xác nhận bốn profile trên một môi trường, không thay reviewer hoặc cross-check từng thành viên.

## 5.2. Kết quả kiểm thử

| Ca | Kết quả ghi nhận | Ý nghĩa / giới hạn | Hồ sơ |
|---|---|---|---|
| TC-01, P2P 3-app | 201/SUCCESS; LMS ghi danh, Finance tạo hóa đơn; hai ID khớp | Baseline P2P; metadata lượt TV1 | [Case](../../evidence/TC-01/case.md) |
| TC-02, Hub 3-app | 201/SUCCESS; Hub ghi 2 delivery tới LMS/Finance | Baseline Hub; metadata lượt TV2 | [Case](../../evidence/TC-02/case.md) |
| TC-03, P2P 4-app | Notification SIMULATED; ba đích được gọi | Mở rộng P2P, có snapshot/diff | [Case](../../evidence/TC-03/case.md) |
| TC-04, Hub 4-app | 201/SUCCESS; ba đích SUCCESS, Notification SIMULATED | Mở rộng Hub; smoke lại trong GUIDE01 | [Case/diff](../../evidence/TC-04/case.md) |
| TC-05, Hub dừng | 503/FAILED sau 2,2 giây; đích còn health nhưng không có ghi mới; Hub chạy lại không gửi bù | SPOF của luồng Hub đã thử; đích không bị dừng | [Case](../../evidence/TC-05/case.md), [response](../../evidence/TC-05/response.json), [after](../../evidence/TC-05/after.json) |
| TC-06, Finance dừng P2P 4-app | 200/PARTIAL; LMS/Notification có bản ghi, Finance không có hóa đơn; không gửi bù | Lỗi một đích không ngăn thử đích khác | [Case](../../evidence/TC-06/case.md) |
| TC-07, Finance dừng Hub 4-app | 200/PARTIAL; LMS/Notification SUCCESS, Finance TIMEOUT/FAILED; Hub ghi 3 delivery; không rollback/gửi bù | Hub tiếp tục route đích độc lập | [Case](../../evidence/TC-07/case.md), [logs](../../evidence/TC-07/logs.txt), [after](../../evidence/TC-07/after.json) |
| TC-08, DUP01 | Ba API đích 201 → 200 → 409; count không tăng do lặp/xung đột | Idempotency destination, không phải E2E đa process | [Run](../../evidence/TC-08/run.json) |
| TC-09, sai/trùng | P2P và Hub chặn validation/trùng theo contract; đích không tăng dữ liệu | Baseline 3-app | [P2P](../../evidence/TC-09/p2p/case.md), [Hub](../../evidence/TC-09/hub/case.md) |

Commit, thời gian, môi trường và người chạy là metadata từng case, không suy ra từ phân công/reviewer.

## 5.3. Đối soát dữ liệu

Academic tạo `event_id` và `registration_id`. Dùng hai ID để lọc Academic `GET /registrations`, LMS `GET /enrollments`, Finance `GET /invoices`, Notification `GET /notifications`; Hub dùng `GET /logs?event_id=...`. Lượt Hub 4-app GUIDE01 có một dòng matching ở mỗi ứng dụng, ba đích SUCCESS và Notification SIMULATED. Response ở [manual-demo.json](../../evidence/GUIDE01_validation_20261204_1918/manual-demo.json). Snapshot TC-05/07 thể hiện dịch vụ nào lưu dữ liệu sau lỗi. GET đối soát là thao tác đọc, không phải quan hệ nghiệp vụ. Cần đọc `integration_status` cùng HTTP status; PARTIAL không có nghĩa mọi đích đã hoàn tất.

## 5.4. Quan hệ tích hợp và số POST

Một **quan hệ** là cạnh gọi nghiệp vụ giữa hai ứng dụng. Một **POST nghiệp vụ** là một lần gửi trên cạnh trong một đăng ký thành công. Bảng không phải tổng request của test run; loại trừ client→Academic, health, GET đối soát, reset/runner và TCP.

| Cấu hình | Quan hệ P2P | Quan hệ Hub | POST nội bộ P2P | POST nội bộ Hub |
|---|---:|---:|---:|---:|
| 3-app | 2 | 3 | 2 | 3 |
| 4-app | 3 | 4 | 3 | 4 |

P2P 3-app: Academic→LMS, Academic→Finance. Hub 3-app: Academic→Hub, Hub→LMS, Hub→Finance. Bật Notification thêm Academic→Notification ở P2P và Hub→Notification ở Hub. Client/route và TC-01–04 là nguồn đối chiếu; xem [bảng phân rã](../connection_counts.md).

Hub `GET /logs` ghi downstream deliveries: 2 ở 3-app, 3 ở 4-app. Nó không ghi POST Academic→Hub, dù đó vẫn là một POST nghiệp vụ và một quan hệ. Ca lỗi tính lần gọi đã thử; demo không retry tự động. Không suy tổng HTTP request của test từ delivery log.

## 5.5. Mở rộng Notification

| Kiến trúc | Thay đổi trong demo | Ứng dụng cũ cần sửa | Bằng chứng |
|---|---|---|---|
| P2P 3→4 | Academic thêm mapping/lời gọi Notification; dùng lại dịch vụ NOT01 có từ baseline | Academic | [Diff](../../docs/P2P_VS_HUB_CHANGE_DIFF.md), [TC-03](../../evidence/TC-03/case.md) |
| Hub 3→4 | Hub thêm route, mapper, ACK; dùng lại dịch vụ NOT01 có từ baseline | Hub; Academic/LMS/Finance giữ nguyên nghiệp vụ | [Diff](../../evidence/TC-04/diff_hub.txt), [TC-04](../../evidence/TC-04/case.md) |

Đây là diff của repo demo, không khẳng định mọi triển khai cần chính xác số file như vậy.

## 5.6. Phân tích lỗi

**TC-05 — Hub dừng:** Academic lưu đăng ký FAILED; gửi Hub gặp CONNECTION_ERROR và trả 503. LMS, Finance, Notification vẫn health 200 nhưng không có dòng mới. Sau khi Hub chạy lại, không có dữ liệu mới cho event; không tự replay. Kết luận SPOF chỉ áp dụng cho luồng Hub đã kiểm tra.

**TC-06 — Finance dừng trong P2P:** Academic vẫn thử các lời gọi độc lập. LMS và Notification thành công, Finance lỗi; trạng thái PARTIAL. Dữ liệu thành công không rollback, Finance không được tự gửi bù.

**TC-07 — Finance dừng trong Hub:** Hub ghi LMS SUCCESS, Finance FAILED/TIMEOUT, Notification SUCCESS; Academic trả 200/PARTIAL. Khi Finance chạy lại, không có hóa đơn cho event, không tự phát lại. PARTIAL nghĩa là một phần đích thành công, không khẳng định học phí hoàn tất.

## 5.7. Giới hạn

2,2 giây ở TC-05 và timeout khoảng 2 giây của Finance ở TC-07 là số đo riêng của các case/môi trường đó. Suite/smoke time không phải latency một request; chưa có benchmark để kết luận throughput/tải. OPT01 không được báo cáo như kết quả.

GUIDE01 đã có lượt cài sạch và chạy bốn profile trong một môi trường Windows ngày 04/12. Chưa chứng minh ba thành viên tự chạy trên ba máy; cross-check toàn nhóm cần checklist riêng. [Environment](../../evidence/GUIDE01_validation_20261204_1918/environment.txt), [smoke](../../evidence/GUIDE01_validation_20261204_1918/smoke-runner.txt).

## Nguồn

[API contract](../../docs/API_CONTRACT.md) · [Test matrix](../../docs/TEST_MATRIX.md) · [bảng quan hệ](../connection_counts.md) · [sequence diagram](../../docs/diagrams/sequence_p2p_vs_hub.mmd) · [suite](../../evidence/GUIDE01_validation_20261204_1918/pytest-full.txt)
