# Ma trận kiểm thử và bằng chứng — Chủ đề 05

**Cập nhật hiện hành: 04/12/2026.** Bản ghép Git đạt **282 test, 0 failed/error/skipped** trong venv mới; xem [hồ sơ bản ghép](../evidence/git_sync_20261204/README.md), gồm hai ca FAILH Hub4 TC-05/07. Lượt TV1 trước ghép đạt 280 test và bảy ca HTTP theo [hồ sơ riêng](../evidence/deep_source_review_20261204/README.md). Lượt GUIDE01 Windows/Python 3.12.6 ghi nhận 237 test, bốn profile smoke và hai ca FAILH theo [hồ sơ GUIDE01](../evidence/GUIDE01_validation_20261204_1918/). Mỗi lượt giữ metadata và số liệu riêng; không cộng số test hoặc suy ra ba thành viên đã cross-check trên ba máy. Các ca đã có sản phẩm được chốt kỹ thuật theo [quyết định](CHOT_KY_THUAT_TV1.md); M05 toàn nhóm vẫn cần xác nhận theo phân công.
Mỗi người viết test phần mình; TV3 cung cấp fixture/khung chạy và tổng hợp, không làm thay toàn bộ kiểm thử.

---

## 1. Ma trận truy vết TC-01 đến TC-10

| Mã | Cấu hình / Tình huống | Chủ trì / Việc | Dữ liệu đầu vào từ `test_cases.json` | Kết quả kỳ vọng | Bằng chứng tối thiểu |
|---|---|---|---|---|---|
| **TC-01** | ARCH=P2P, ENABLE_NOTIFICATION=0; đăng ký hợp lệ baseline | TV1 / E2EP | `TC-VALID-01` (SV001, THHT01, 2026-1) | Academic 201/SUCCESS; 1 enrollment tại LMS; 1 invoice tại Finance (1.500.000 VND); **2 quan hệ gọi** (Academic→LMS, Academic→Finance) | `evidence/TC-01/`: request, response Academic, GET LMS/Finance theo event_id |
| **TC-02** | ARCH=HUB, ENABLE_NOTIFICATION=0; cùng nghiệp vụ TC-01 | TV2 / E2EH | `TC-VALID-01` (SV001, THHT01, 2026-1) — ID mới | Academic 201/SUCCESS; Hub log 2 deliveries; dữ liệu LMS/Finance tương đương TC-01; **3 quan hệ gọi** (Academic→Hub, Hub→LMS, Hub→Finance) | `evidence/TC-02/`: response Academic, payload Hub trước/sau mapping, Hub GET /logs, GET đích |
| **TC-03** | ARCH=P2P, ENABLE_NOTIFICATION=1; mở rộng từ baseline P2P | TV1 / EXTP | `TC-VALID-02` (SV002, THHT02, 2026-1) | Thêm Notification SIMULATED; **3 quan hệ gọi** (Academic→LMS, Academic→Finance, Academic→Notification); xác định tệp/hàm/config đổi so baseline | `evidence/TC-03/`: diff code, request/response Notification, GET /notifications |
| **TC-04** | ARCH=HUB, ENABLE_NOTIFICATION=1; mở rộng từ baseline Hub | TV2 / EXTH | `TC-VALID-02` (SV002, THHT02, 2026-1) — ID mới | Notification thêm vào Hub route; **4 quan hệ gọi** (Academic→Hub, Hub→LMS, Hub→Finance, Hub→Notification); xác minh app cũ (Academic/LMS/Finance) không đổi code | `evidence/TC-04/`: diff Hub router/config, Hub log 3 deliveries, GET /notifications |
| **TC-05** | ARCH=HUB, ENABLE_NOTIFICATION=1; **dừng Hub** trước khi gửi | TV2 / FAILH | `TC-VALID-03` (SV003, THHT03, 2026-1) | Academic 503/FAILED trong ngân sách timeout (≤8 s); các đích còn health nhưng **không có bản ghi mới**; Academic có thể đã lưu yêu cầu với FAILED; Hub là SPOF | `evidence/TC-05/`: health trước/sau, response Academic (503), GET academic registrations, GET đích (không tăng) |
| **TC-06** | ARCH=P2P, ENABLE_NOTIFICATION=1; **dừng Finance** | TV1 / FAILP | `TC-VALID-04` (SV004, THHT01, 2026-1) | Academic 200/PARTIAL; LMS ENROLLED + Notification SIMULATED thành công; Finance lỗi CONNECTION_ERROR; **không tự rollback** | `evidence/TC-06/`: health Finance (down), response Academic (PARTIAL), GET LMS/Notification (có), GET Finance (không có) |
| **TC-07** | ARCH=HUB, ENABLE_NOTIFICATION=1; **dừng Finance** | TV2 / FAILH | `TC-VALID-05` (SV005, THHT02, 2026-1) | Academic 200/PARTIAL; Hub log: LMS/Notification SUCCESS, Finance FAILED; đối chiếu chính sách PARTIAL với TC-06 | `evidence/TC-07/`: Hub GET /logs (3 entries), GET đích, so sánh PARTIAL policy |
| **TC-08** | Idempotency: gửi lặp cùng event_id; sau đó đổi payload giữ ID | TV3 / DUP01 | `TC-DUP-02`; dùng event_id cố định giả lập | Lần 1: 201 + bản ghi mới. Lần 2 (cùng payload): 200 + bản ghi cũ, DB **không tăng**. Lần 3 (đổi payload): **409 EVENT_CONFLICT** | `evidence/TC-08/`: 3 cặp request/response, COUNT bản ghi mỗi đích trước và sau |
| **TC-09** | Hai kiến trúc: input sai + đăng ký trùng nghiệp vụ | TV1 (P2P) / TV2 (Hub) / E2EP & E2EH | `TC-INVALID-01` đến `TC-INVALID-06`; `TC-DUP-01` | Input sai → 422 VALIDATION_ERROR, **không phát sinh** bản ghi đích; trùng nghiệp vụ → 409 REGISTRATION_EXISTS tại Academic, **không phát lại** event; số bản ghi giữ nguyên | `evidence/TC-09/p2p/`, `evidence/TC-09/hub/`: response, GET count trước/sau |
| **TC-10** | Cài sạch, chạy chéo toàn bộ theo README | ALL / GUIDE01; TV3 tổng hợp | Dữ liệu từ `seed_data.json`; đặt lại DB trước mỗi lượt | Mỗi người chạy được cả hai kiến trúc, mở rộng Notification và một kịch bản lỗi; ghi môi trường/phiên bản thực tế | `evidence/TC-10/`: checklist từng người, lệnh đầy đủ, lỗi quan sát và cách xử lý |

> [!NOTE]
> TC-01/02 chứng minh trao đổi dữ liệu thật với cùng nghiệp vụ.
> TC-03/04 chứng minh phạm vi sửa khi mở rộng (P2P vs Hub).
> TC-05 chứng minh ảnh hưởng Hub dừng (SPOF) theo yêu cầu đề.
> TC-06–09 bổ sung chính sách lỗi và idempotency.
> TC-10 kiểm tra khả năng chạy lại và hiểu toàn bộ demo.

---

## 2. Quy ước đếm quan hệ tích hợp

| Demo | Kiến trúc P2P | Kiến trúc Hub |
|---|:---:|:---:|
| 3 app (Academic, LMS, Finance) | **2** (Academic→LMS, Academic→Finance) | **3** (Academic→Hub, Hub→LMS, Hub→Finance) |
| 4 app (thêm Notification) | **3** (+Academic→Notification) | **4** (+Hub→Notification) |

> [!IMPORTANT]
> **Quy tắc đếm:** Chỉ đếm **quan hệ tích hợp nghiệp vụ** (chiều gọi giữa các app trong một luồng đăng ký). Loại trừ: request Postman/client bên ngoài gọi vào Academic, lời gọi `GET` kiểm tra sau chạy, `GET /health`, kết nối TCP nền.
>
> Hub làm **tăng** số quan hệ gọi (3 thay vì 2 ở baseline 3-app), nhưng **giảm** coupling: Academic không biết địa chỉ LMS/Finance; Hub tập trung mapping/routing. Đây là điểm so sánh cốt lõi của chủ đề.

---

## 3. Quy trình thu bằng chứng mỗi ca

1. Ghi môi trường: `ARCH`, `ENABLE_NOTIFICATION`, phiên bản mã (commit/snapshot), Python/thư viện, thời điểm chạy.
2. Dừng tiến trình ca trước; reset dữ liệu demo đúng đường dẫn (`runtime/`); khởi động và đợi `/health` trả `200`.
3. Dùng **input và ID mới** cho mỗi ca (trừ ca kiểm tra nhận lặp TC-08 cố tình dùng lại ID).
4. Lưu snapshot dữ liệu **trước** khi gửi (bằng `GET`).
5. Thực hiện thao tác chính (gửi request / dừng service đúng cách ở ca lỗi).
6. Lưu: request JSON, response HTTP (mã + body), log liên kết `event_id`/`registration_id`, `GET` dữ liệu sau chạy.
7. Ghi kết quả thực tế: **Đạt / Không đạt / Chưa chạy** — không ghi trước "Đạt" khi chưa có bằng chứng.

---

## 4. Mẫu ghi kết quả ca kiểm thử

Mỗi thư mục `evidence/TC-NN/` nên có:

| Tệp | Nội dung |
|---|---|
| `case.md` | Cấu hình, bước thực hiện, kỳ vọng, kết quả thật, nhận xét sai khác, người chạy |
| `request.json` | Payload gửi lên Academic (hoặc tới Hub) |
| `response.json` | Response HTTP nhận được (mã + body đầy đủ) |
| `before.json` | Snapshot `GET` dữ liệu trước khi gửi |
| `after.json` | Snapshot `GET` dữ liệu sau khi gửi |
| `logs.txt` | Log liên kết `event_id`/`registration_id` từ terminal/Hub |

> [!WARNING]
> Không điền trước số thời gian đo, số bản ghi, hoặc ghi "Đạt" khi chưa chạy thực tế.
> Hình Postman/terminal chỉ **bổ sung minh họa**, không thay thế dữ liệu đối soát JSON.

---

## 5. Kết quả đã có và phần đang chờ

| Mã ca | Phiên bản / Cấu hình | Kết quả thật | Giới hạn | Chủ trì / Reviewer theo phân công | Bằng chứng |
|---|---|---|---|---|---|
| TC-01 | Baseline P2P và bản ghép | Đạt; E2EP đã chốt | Ba app thật, học phí/ID đúng | TV1 / TV3 | [Case](../evidence/TC-01/case.md) |
| TC-02 | Baseline Hub và bản ghép | Đạt; E2EH đã chốt | Ca này kiểm tra baseline ba app; Hub4 được ghi riêng tại TC-04 | TV2 / TV3 | [Case](../evidence/TC-02/case.md) |
| TC-03 | P2P 4-app sau baseline đóng băng | Đạt; EXTP đã chốt | Notification SIMULATED; có diff/snapshot | TV1 / TV3 | [Case](../evidence/TC-03/case.md) |
| TC-04 | Hub 4-app, PR #22 và smoke GUIDE01 | Đạt kỹ thuật; smoke lại 04/12 | Ba đích SUCCESS, thông báo SIMULATED; không thay cross-check ba máy | TV2 / TV1 (EXTH theo kế hoạch) | [Case](../evidence/TC-04/case.md), [smoke](../evidence/e2e00_smoke_20261204_1918/hub_4app/) |
| TC-05 | Hub 4-app, dừng Hub | Đạt kỹ thuật; 2/2 FAILH tests đạt trong validation 04/12 | 503/FAILED; đích còn health, không có ghi mới/replay; case giữ metadata lượt gốc | TV2 / TV3 | [Case](../evidence/TC-05/case.md), [FAILH run](../evidence/GUIDE01_validation_20261204_1918/failh.txt) |
| TC-06 | P2P 4-app, Finance dừng | Đạt; FAILP đã chốt | PARTIAL; không tự gửi bù sau khôi phục | TV1 / TV3 | [Case](../evidence/TC-06/case.md) |
| TC-07 | Hub 4-app, dừng Finance | Đạt kỹ thuật; 2/2 FAILH tests đạt trong validation 04/12 | 200/PARTIAL; LMS/Notification SUCCESS, Finance FAILED, 3 logs; không rollback/replay | TV2 / TV3 | [Case](../evidence/TC-07/case.md), [FAILH run](../evidence/GUIDE01_validation_20261204_1918/failh.txt) |
| TC-08 | Ba dịch vụ đích | Đạt; DUP01 đã chốt | TestClient trong tiến trình, không phải E2E qua cổng mạng | TV3 / TV2 | [Run](../evidence/TC-08/run.json) |
| TC-09 (P2P) | P2P 3-app | Đạt; thuộc E2EP | Sai/trùng không tăng dữ liệu đích | TV1 / TV3 | [Case](../evidence/TC-09/p2p/case.md) |
| TC-09 (Hub) | Hub 3-app | Đạt; thuộc E2EH | Sai/trùng không tăng dữ liệu đích | TV2 / TV3 | [Case](../evidence/TC-09/hub/case.md) |
| TC-10 | Một môi trường Windows/Python 3.12.6, GUIDE01 04/12 | Cài sạch, 237 test và bốn smoke profile; cross-check ba thành viên chưa xác nhận | Một môi trường không đại diện ba máy/người | ALL / TV3 tổng hợp | [Environment](../evidence/GUIDE01_validation_20261204_1918/environment.txt), [suite](../evidence/GUIDE01_validation_20261204_1918/pytest-full.txt), [smoke](../evidence/GUIDE01_validation_20261204_1918/smoke-runner.txt) |

Người chủ trì/reviewer trong bảng là phân công; lượt agent kiểm tra theo ủy quyền TV1 không được ghi thành chữ ký hay lượt chạy của TV2/TV3. [Rà soát hiện hành 04/12](../evidence/deep_source_review_20261204/README.md); kết quả cũ giữ theo ngày tạo.

---

## 6. Điều kiện nghiệm thu cuối

- Các ca **bắt buộc** TC-01–05 và TC-09 phải có bằng chứng đầy đủ.
- Các ca TC-06–08 và TC-10 đã phân công phải có bằng chứng tương ứng trước khi chốt công việc; phần TV1 của TC-10 không thay nghiệm thu toàn bộ M05.
- Không còn lỗi chặn luồng chính hay cài đặt lại từ đầu.
- Sơ đồ, code, README, báo cáo và số liệu (quan hệ gọi, học phí, event_id) **khớp nhau** xuyên suốt.
- OPT01 (đo latency) là tùy chọn — không chặn nghiệm thu, không thay thế bất kỳ ca bắt buộc nào.

---

## 7. Thứ tự phụ thuộc và chạy song song

- TV1 viết E2EP / TV2 viết E2EH khi contract và fixture đủ; phần chạy phải đợi dịch vụ thật.
- TC-03 chỉ cần baseline P2P (TC-01) + Notification; TC-04 chỉ cần baseline Hub (TC-02) + Notification.
- TC-06 chờ P2P 4-app đạt; TC-05/07 chờ Hub 4-app đạt — không cần chờ mốc tổng hợp M03.
- Các ca tắt service (TC-05/06/07) phải chạy **tuần tự** trên cùng cụm, hoặc dùng cổng/thư mục DB riêng nếu chạy song song.
- TV3 tổng hợp sau khi mỗi ca có bằng chứng; không ghi "Đạt" thay người chạy.

---

## 8. Lịch sử ghép nối 02/12/2026

- Shared E2E00 now starts/stops/resets isolated runtimes and verifies teardown. Hub baseline has six real HTTP cases. DUP01 has three destination API tests.
- Whole suite: 180 passed. Separate scenarios for P2P 3-app, Hub 3-app, and P2P 4-app passed; this does not certify TC-10 clean installs or pending Hub extension/failure work.
- Current findings, decisions and evidence: [MERGE_REVIEW_20261202.md](MERGE_REVIEW_20261202.md). Historical 01/12 counts and findings are retained in their dated reports.
