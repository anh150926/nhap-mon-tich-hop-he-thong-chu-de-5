# Chương 4. Triển khai hai kiến trúc và mở rộng

**Chủ trì:** TV2 (`REP02`) tổng hợp; TV1 cung cấp phần P2P (`report/contributions/p2p_implementation.md`); TV3 cung cấp Sequence Diagram (`REP03`).  
**Trạng thái:** Đã rà soát và cập nhật khớp với mã nguồn triển khai (`E2EP`/`E2EH`, `EXTP`/`EXTH`, `FAILH`), bảng diff thực tế (`docs/P2P_VS_HUB_CHANGE_DIFF.md`) và hai sơ đồ Hub đã kiểm chứng (`arch_hub_3app_verified`, `arch_hub_4app_verified`); chỉ còn chờ TV3 bổ sung 4 Sequence Diagram ở mục 4.5 (`REP03`).

---

## 4.1. Kiến trúc P2P — Baseline 3 app

Trong chế độ Point-to-Point (`ARCH=P2P`, `ENABLE_NOTIFICATION=0`), ứng dụng nguồn **Academic** (`8001`) trực tiếp điều phối toàn bộ luồng tích hợp tới hai ứng dụng đích là **LMS** (`8002`) và **Finance** (`8003`) mà không qua thành phần trung gian:

1. Client gửi `POST /registrations` tới `Academic` (`8001`).
2. `Academic` kiểm tra danh mục, sinh `registration_id` và `event_id`, lưu bản ghi `PENDING` vào `academic.db`.
3. `Academic` gọi `services/academic/p2p_client.py` để gửi HTTP tuần tự:
   - Ánh xạ sang schema LMS (`learner_code`, `full_name`, `class_id`, `semester`) → `POST http://127.0.0.1:8002/enrollments`.
   - Ánh xạ sang schema Finance (`payer_id`, `course_ref`, `credits`, `semester`) → `POST http://127.0.0.1:8003/invoices`.
4. `p2p_client.py` bắt lỗi độc lập từng đích (timeout `2s`, không retry `POST`), tổng hợp `integration_status` (`SUCCESS` / `PARTIAL` / `FAILED`) và cập nhật lại `academic.db`.

- **Mức độ gắn kết (Coupling):** Chặt — `Academic` phải đọc cấu hình địa chỉ URL của cả `LMS` và `Finance`, đồng thời chứa trực tiếp mã nguồn ánh xạ schema của từng đích.
- **Số quan hệ tích hợp (3 app):** **2** quan hệ (`Academic → LMS`, `Academic → Finance`).

*(Chi tiết triển khai `p2p_client.py` đối chiếu thêm tại `report/contributions/p2p_implementation.md` của TV1.)*

---

## 4.2. Kiến trúc P2P — Mở rộng 4 app (thêm Notification)

Sau khi đóng băng baseline 3 ứng dụng (`evidence/baseline_3app/p2p/`), nhánh P2P mở rộng sang 4 ứng dụng bằng cách triển khai dịch vụ **Notification** (`8004`, `POST /notify`) và bật `ENABLE_NOTIFICATION=1` (`EXTP`):

- **Thay đổi bắt buộc tại ứng dụng nguồn (`Academic`):**
  - Sửa `services/academic/p2p_client.py` để bổ sung hàm ánh xạ payload Notification (`recipient`, `channel=mock`, `content`, `event_id`, `registration_id`); kỳ học nằm trong `content` và thêm lời gọi HTTP thứ ba tới `Notification` (`8004`).
  - Dùng cấu hình `NOTIFICATION_URL` đã có sẵn ở baseline và bỏ chặn `ARCH=P2P` + `ENABLE_NOTIFICATION=1` trong `services/academic/app.py`.
- **Ứng dụng cũ không đổi:** `LMS` và `Finance` giữ nguyên mã nguồn.
- **Phạm vi thực nghiệm:** Hai tệp backend Academic đổi (`app.py`, `p2p_client.py`); config/event/schema chung và dịch vụ đích đã có từ baseline không đổi. Xem `docs/P2P_VS_HUB_CHANGE_DIFF.md`.
- **Số quan hệ tích hợp (4 app):** **3** quan hệ (`Academic → LMS`, `Academic → Finance`, `Academic → Notification`).

---

## 4.3. Kiến trúc Hub-and-Spoke — Baseline 3 app

Trong chế độ Hub-and-Spoke (`ARCH=HUB`, `ENABLE_NOTIFICATION=0`), **Integration Hub** (`8000`) đứng giữa làm điểm điều phối, ánh xạ và ghi nhật ký tập trung cho luồng từ **Academic** (`8001`) sang **LMS** (`8002`) và **Finance** (`8003`):

![Sơ đồ kiến trúc Hub-and-Spoke — Baseline 3 ứng dụng](../../docs/diagrams/arch_hub_3app_verified.png)

1. `Academic` sau khi lưu `PENDING` gọi `services/academic/hub_client.py`, gửi **một sự kiện chuẩn (`COURSE_REGISTERED`)** duy nhất tới `POST http://127.0.0.1:8000/events/register` với timeout `HUB_TIMEOUT_SECONDS = 8s`.
2. `Integration Hub` (`hub/app.py`) kiểm tra nghiêm ngặt cấu trúc sự kiện (chặn `credits` sai kiểu, `notification_recipient` rỗng) rồi chuyển cho `hub/router.py`:
   - Đọc danh sách đích từ `hub/routes.json`.
   - Gọi `hub/transformers.py` (`map_lms_payload`, `map_finance_payload`) để chuyển đổi sang schema từng đích.
   - Gửi HTTP tuần tự tới `LMS` (`8002`) và `Finance` (`8003`) với timeout `HUB_TARGET_TIMEOUT = 2s`, kiểm tra ACK từng đích (`enrollment_id`/`ENROLLED`, `invoice_id`/`CREATED`).
   - Ghi nhật ký điều phối tập trung qua `record_delivery()` (`hub/logger.py` — `LOG01`).
3. `Hub` tổng hợp `integration_status` và trả phản hồi về `hub_client.py` (`200` cho `SUCCESS`/`PARTIAL`, `502` cho `FAILED`). `hub_client.py` xác thực ID, cấu trúc `deliveries` và trạng thái, rồi trả kết quả cho Academic; `services/academic/app.py` gọi repository lưu kết quả vào `academic.db`. Nếu không nhận được phản hồi từ Hub do lỗi kết nối/timeout, Academic trả `503` / `FAILED`.

- **Mức độ gắn kết (Coupling):** Lỏng — `Academic` chỉ biết duy nhất `HUB_URL`; `common/config.py` bỏ qua hoàn toàn địa chỉ các dịch vụ đích khi `ARCH=HUB`, và `hub_client.py` không import `p2p_client`.
- **Số quan hệ tích hợp (3 app):** **3** quan hệ (`Academic → Hub`, `Hub → LMS`, `Hub → Finance`).

---

## 4.4. Kiến trúc Hub — Mở rộng 4 app (thêm Notification)

**EXTH đã triển khai và ghép qua PR #22 ngày 03/12; `TC-04` và smoke Hub4 đã đạt.** Baseline Hub trước mở rộng được giữ tại `evidence/baseline_3app/hub/` (`78716ca`). Bản mở rộng `ae987f5` tích hợp sang 4 ứng dụng bằng cách kết nối dịch vụ **Notification** (`8004`, `POST /notify`) với `ENABLE_NOTIFICATION=1` (`EXTH`):

![Sơ đồ kiến trúc Hub-and-Spoke — Mở rộng 4 ứng dụng](../../docs/diagrams/arch_hub_4app_verified.png)

- **Thay đổi tập trung tại `Integration Hub`:**
  - Bổ sung route `notification` trong `hub/routes.json`.
  - Thêm hàm ánh xạ payload Notification trong `hub/transformers.py` (sử dụng trường `notification_recipient` đã có sẵn trong sự kiện chuẩn ngay từ baseline).
  - Bổ sung quy tắc kiểm tra ACK cho `notification` (`notification_id`/`SIMULATED`) trong `hub/router.py`.
- **Ứng dụng cũ không đổi:** **`Academic` không sửa một dòng mã nguồn nào**; `LMS` và `Finance` cũng giữ nguyên.
- **Phạm vi thay đổi backend thực tế:** Sửa ba tệp `hub/router.py`, `hub/routes.json`, `hub/transformers.py`; dùng lại dịch vụ Notification (`NOT01`) đã có, không sửa code `Academic`/`LMS`/`Finance`/`Notification`. Runner, fixture và test cũng được bổ sung, được đếm riêng khỏi backend. Xem [Diff và review](../../docs/P2P_VS_HUB_CHANGE_DIFF.md).
- **Hành vi lỗi đã kiểm chứng (`FAILH`):** Khi `Integration Hub` dừng (`TC-05`), `Academic` trả `503` (`integration_status = FAILED`, `target: "hub"`) và không phát sinh bản ghi mới ở các đích; khi `Finance` dừng (`TC-07`), `Hub` vẫn điều phối `LMS` và `Notification` thành công, trả `200` (`integration_status = PARTIAL`) và không tự rollback/gửi bù sau khi bật lại dịch vụ.
- **Số quan hệ tích hợp (4 app):** **4** quan hệ (`Academic → Hub`, `Hub → LMS`, `Hub → Finance`, `Hub → Notification`).

---

## 4.5. Sequence Diagram — TV3 cung cấp

*(Chờ TV3 hoàn thiện ở `REP03` và nhúng hình từ `docs/sequence/` hoặc `docs/diagrams/` sau khi đối chiếu với luồng chạy thật.)*

Danh sách 4 biểu đồ tuần tự cần đưa vào mục này:
1. Luồng đăng ký thành công P2P (baseline 3 app) — `TC-01`.
2. Luồng đăng ký thành công Hub-and-Spoke (baseline 3 app) — `TC-02`.
3. Luồng lỗi một phần P2P khi `Finance` dừng (`PARTIAL`) — `TC-06`.
4. Luồng điểm lỗi đơn (SPOF) khi `Integration Hub` dừng (`503 FAILED`) — `TC-05`.

---

## 4.6. So sánh phạm vi thay đổi khi mở rộng

| Thành phần | P2P: 3 → 4 app (`EXTP`) | Hub: 3 → 4 app (`EXTH`) |
|---|---|---|
| **Academic** | Cần sửa (thêm ánh xạ và lời gọi Notification) | Không đổi |
| **LMS** | Không đổi | Không đổi |
| **Finance** | Không đổi | Không đổi |
| **Integration Hub** | Không có trong kiến trúc | Cần sửa (thêm route, mapper, kiểm tra ACK) |
| **Notification trong luồng mở rộng** | Dùng lại dịch vụ NOT01 đã có | Dùng lại dịch vụ NOT01 đã có |

Bảng được đối chiếu theo patch EXTP và EXTH tại [bảng thay đổi thực tế](../../docs/P2P_VS_HUB_CHANGE_DIFF.md). CMP01 đã có [đối soát dữ liệu bốn cấu hình](../connection_counts.md) và TV1 review đạt; đếm quan hệ vẫn được tách khỏi kiểm chứng dữ liệu nghiệp vụ.

---

## Hình, bảng, nguồn và bằng chứng

- **Hình, bảng đã đưa vào chương:**
  - Hình 4.1 — Sơ đồ kiến trúc Hub-and-Spoke baseline 3 ứng dụng (`docs/diagrams/arch_hub_3app_verified.png`, nguồn `.svg`/`.mmd`, mục 4.3).
  - Hình 4.2 — Sơ đồ kiến trúc Hub-and-Spoke mở rộng 4 ứng dụng (`docs/diagrams/arch_hub_4app_verified.png`, nguồn `.svg`/`.mmd`, mục 4.4).
  - Bảng 4.1 — So sánh phạm vi thay đổi khi mở rộng từ 3 lên 4 ứng dụng giữa P2P và Hub (mục 4.6).
- **Nguồn nội bộ và bằng chứng đã đối chiếu:** `report/DE_CUONG_BAO_CAO.md`, `docs/API_CONTRACT.md`, `docs/P2P_VS_HUB_CHANGE_DIFF.md`, `common/config.py`, `services/academic/app.py`, `services/academic/hub_client.py`, `hub/app.py`, `hub/router.py`, `hub/transformers.py`, `services/lms/repository.py`, `evidence/TC-05`, `evidence/TC-07`.
- **Đầu vào chờ bổ sung trước khi chốt bản cuối:**
  - 4 Sequence Diagram từ TV3 (`REP03`, mục 4.5).
