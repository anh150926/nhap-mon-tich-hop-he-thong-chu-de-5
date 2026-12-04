# Đề cương báo cáo Chủ đề 05
# So sánh kiến trúc Point-to-Point và Hub-and-Spoke trong EAI

**Phiên bản rà soát:** DOC01 đã chốt kỹ thuật; cập nhật ghi chú đồng bộ ngày 04/12/2026. Chủ trì TV3, review TV1 theo kế hoạch. Các bảng khung bên dưới là đề cương, không tự thay kết quả thực nghiệm.
**Trạng thái:** Xem [hồ sơ hiện hành 04/12](../docs/TV1_DEN_0812.md) và [quy cách trình bày](QUY_CACH_BAO_CAO.md). Đề cương đã đối chiếu yêu cầu/contract ngày 02/12; chưa phải báo cáo kết quả cuối. Bằng chứng hiện có ở docs/MERGE_REVIEW_20261202.md; checklist nghiệm thu đến 03/12 ở docs/NGHIEM_THU_DEN_0312.md.

> [!IMPORTANT]
> **Quy tắc bất biến:** Không ghi trạng thái/ảnh/đường dẫn dự kiến như kết quả đã kiểm chứng.
> Chỉ hoàn thiện số liệu và nhận xét sau đầu vào nghiệm thu tương ứng.
> TV3 ghép bản cuối từ nội dung từng thành viên; chốt trước buổi tổng hợp 07/12.

---

## Chương 1. Bài toán, mục tiêu và phạm vi

**Chủ trì:** TV1 / REP01. **File:** `chapters/01_bai_toan.md`

### 1.1 Bài toán và bối cảnh

Hệ thống đăng ký học phần trong một trường đại học giả lập gồm bốn ứng dụng độc lập:

- **Academic** (cổng 8001): Hệ thống nguồn — tiếp nhận yêu cầu đăng ký, kiểm tra danh mục sinh viên/học phần/học kỳ, tạo định danh duy nhất (`event_id`, `registration_id`) và điều phối tích hợp theo kiến trúc được chọn.
- **LMS** (cổng 8002): Hệ thống Quản lý Học tập — ghi danh sinh viên vào lớp học.
- **Finance** (cổng 8003): Hệ thống Tài chính — tính và lưu hóa đơn học phí theo đơn giá riêng của Finance.
- **Notification** (cổng 8004): Hệ thống thông báo giả lập — gửi xác nhận mock qua kênh `mock`, **phần mở rộng bắt buộc theo đề** (`ENABLE_NOTIFICATION=1`); cờ 0 chỉ dùng cho baseline ba app.
- **Hub** (cổng 8000): Trung tâm điều phối trong kiến trúc Hub-and-Spoke — nhận sự kiện từ Academic, thực hiện mapping và routing đến các đích.

### 1.2 Mục tiêu so sánh

| # | Tiêu chí | P2P | Hub |
|---|---|---|---|
| 1 | Số quan hệ tích hợp (3-app / 4-app) | 2 / 3 | 3 / 4 |
| 2 | Coupling | Chặt: Academic biết địa chỉ từng đích | Lỏng: Academic chỉ biết Hub |
| 3 | Phạm vi sửa khi thêm Notification | Sửa Academic + thêm Notification | Chỉ sửa Hub router + thêm Notification |
| 4 | Điểm đơn lỗi (SPOF) | Không có Hub → không có SPOF Hub | Hub đơn lẻ là SPOF: dừng Hub → đích không nhận sự kiện mới qua Hub, ứng dụng đích vẫn có thể hoạt động |
| 5 | Tập trung mapping/logging | Phân tán trong Academic | Tập trung tại Hub |

*(Điền số liệu thực tế TC-01–04 sau khi chạy; bảng trên là kỳ vọng thiết kế.)*

### 1.3 Phạm vi và giới hạn

- **Trong phạm vi:** Demo HTTP đồng bộ, 5 sinh viên / 3 học phần / dữ liệu giả lập, 10 ca kiểm thử TC-01–10, bốn sản phẩm nộp theo đề yêu cầu.
- **Ngoài phạm vi:** Giao thức bất đồng bộ (message queue), retry/replay tự động, rollback phân tán, xác thực người dùng thật, triển khai cloud, đo tải thực tế (ngoại trừ OPT01 nếu nhóm chọn làm).
- **Dữ liệu:** 100% giả lập; email dùng domain `.example`; học phí là giá minh họa, không phải học phí thực tế.

---

## Chương 2. Cơ sở lý thuyết và tiêu chí so sánh

**Chủ trì:** TV1 / REP01. **File:** `chapters/02_co_so_ly_thuyet.md`

### 2.1 Enterprise Application Integration (EAI)

- Định nghĩa và động lực: tích hợp các ứng dụng độc lập mà không cần viết lại.
- Các mẫu tích hợp cơ bản: Point-to-Point (P2P), Hub-and-Spoke, Message Broker, ESB.
- Khái niệm **coupling**: mức độ phụ thuộc lẫn nhau giữa các ứng dụng. Coupling thấp → dễ bảo trì và mở rộng.
- Khái niệm **mapping/routing**: chuyển đổi schema và điều hướng sự kiện đến đúng đích.

### 2.2 Kiến trúc Point-to-Point (P2P)

- Mỗi ứng dụng gọi trực tiếp đến từng ứng dụng đích; không có trung gian.
- Số kênh tích hợp theo công thức đủ cặp: N×(N−1)/2 cặp vô hướng *(mô hình đủ mọi cặp; nếu đếm hai hướng riêng là N×(N−1))*.
- **Trong demo này (một nguồn — Academic):** N−1 kênh (Academic gọi đến N−1 đích). Không áp dụng công thức đủ cặp vì không phải mô hình mọi cặp gọi lẫn nhau.
- Ưu điểm: đơn giản với ít ứng dụng, không phụ thuộc trung gian.
- Nhược điểm: coupling chặt, khó mở rộng khi thêm đích.

### 2.3 Kiến trúc Hub-and-Spoke

- Hub là trung tâm: nhận sự kiện từ Spoke (Academic), ánh xạ schema, định tuyến đến các đích (LMS, Finance, Notification).
- Số kênh tích hợp: N (mỗi Spoke có 1 kênh vào/ra Hub). Demo này: Academic→Hub + Hub→(đích) = 1 + (N−1) = N kênh.
- Ưu điểm: coupling lỏng, tập trung mapping/logging/governance, dễ thêm đích mới.
- Nhược điểm: Hub là điểm đơn lỗi (SPOF); thêm độ trễ 1 lần gọi thêm.
- Phân biệt với ESB/Message Broker: Hub trong demo là HTTP đồng bộ, không phải hàng đợi bất đồng bộ.

### 2.4 Tiêu chí so sánh áp dụng trong báo cáo

| Tiêu chí | Mô tả | Cách đo / Nguồn bằng chứng |
|---|---|---|
| Số quan hệ tích hợp | Số kênh gọi nghiệp vụ trong một luồng đăng ký | Đếm từ code (client calls) + log event_id |
| Coupling | Số ứng dụng Academic phải biết địa chỉ | Đếm URL config trong Academic |
| Phạm vi thay đổi khi mở rộng | Số file/hàm/config phải sửa khi thêm Notification | Diff TC-03 vs TC-04 |
| Tác động SPOF | Hành vi khi Hub / Finance dừng | TC-05, TC-06, TC-07 |
| Tập trung mapping/logging | Nơi chứa logic chuyển đổi schema và nhật ký | Đọc code Academic vs Hub |

> [!NOTE]
> Trích nguồn tài liệu đã đọc khi viết chương này.
> N×(N−1)/2 tăng bậc hai theo N; N−1 tăng tuyến tính. Phân biệt công thức đếm chính xác với bậc tăng trưởng. Demo một nguồn không có công thức đủ cặp; ghi nhận giới hạn của kết luận so với mô hình tổng quát hơn.

---

## Chương 3. Thiết kế chung — nghiệp vụ, dữ liệu và contract

**Chủ trì:** TV2 / REP02 (TV3 cung cấp phần dữ liệu, cả nhóm cung cấp phần dịch vụ). **File:** `chapters/03_thiet_ke_chung.md`

### 3.1 Nghiệp vụ chung

Luồng đăng ký học phần (dùng chung cho cả hai kiến trúc):

```
Client → POST /registrations (Academic)
       → Kiểm tra danh mục → Lưu PENDING → Phát sự kiện COURSE_REGISTERED
       → LMS: ghi danh (ENROLLED)
       → Finance: tạo hóa đơn (CREATED, tính tiền VND)
       → Notification (nếu bật): gửi thông báo mock (SIMULATED)
       → Cập nhật integration_status: SUCCESS / PARTIAL / FAILED
```

### 3.2 Dữ liệu seed (tham chiếu `data/seed_data.json`)

| Thực thể | Số lượng | Ghi chú |
|---|:---:|---|
| Sinh viên | 5 (SV001–SV005) | Tên giả lập, email `@demo.example` |
| Học phần | 3 (THHT01–THHT03) | 3–4 tín chỉ |
| Đơn giá | 6 bản ghi (3 môn × 2 kỳ) | Finance sở hữu; 500.000–550.000 VND/TC |

**Công thức học phí:** `amount = credits × unit_price` (số nguyên VND, Finance tính độc lập).

**Ví dụ chuẩn (TC-VALID-01, TC-01/02 baseline):**
- SV001, THHT01, 2026-1 → 3 TC × 500.000 VND = **1.500.000 VND**

### 3.3 API Contract tóm tắt (nguồn: `docs/API_CONTRACT.md`)

| Endpoint | Phương thức | Mã thành công | Mã lỗi chính |
|---|---|:---:|---|
| Academic `POST /registrations` | Tiếp nhận, tích hợp | 201 / 200 (PARTIAL) | 422, 409, 502, 503 |
| LMS `POST /enrollments` | Ghi danh | 201 / 200 (lặp) | 409 (conflict) |
| Finance `POST /invoices` | Tạo hóa đơn | 201 / 200 (lặp) | 422, 409 |
| Notification `POST /notify` | Mock thông báo | 201 / 200 (lặp) | 422 |
| Hub `POST /events/register` | Nhận event từ Academic | 200 (SUCCESS/PARTIAL) | 422, 502 |

### 3.4 Mapping schema

| Trường nguồn (Academic event) | Trường đích LMS | Trường đích Finance | Trường đích Notification |
|---|---|---|---|
| `student_id` | `learner_code` | `payer_id` | — |
| `student_name` | `full_name` | — | — |
| `course_code` | `class_id` | `course_ref` | — |
| `credits` | — | `credits` | — |
| `semester` | `semester` | `semester` | — |
| `notification_recipient` | — | — | `recipient` |
| `event_id`, `registration_id` | ✓ (giữ nguyên) | ✓ (giữ nguyên) | ✓ (giữ nguyên) |

### 3.5 Quy tắc tích hợp chung

- **SUCCESS:** Tất cả đích được bật đều nhận thành công.
- **PARTIAL:** Ít nhất một đích thành công và có đích lỗi.
- **FAILED:** Tất cả đích lỗi hoặc không kết nối được Hub (HUB mode).
- **Idempotency:** Cùng `event_id` + cùng payload → 200 + bản ghi cũ. Cùng `event_id` + payload khác → 409 EVENT_CONFLICT.
- **Timeout:** 2 s mỗi lời gọi đích; Academic đặt connect/read timeout 8 s cho lời gọi Hub (tối đa 3 đích × 2 s, cộng dự phòng; không đếm Hub là đích nghiệp vụ thứ tư). Đây là timeout connect/read, không phải cận thời gian tuyệt đối của toàn bộ giao dịch.
- **Không tự retry/replay/rollback** trong phạm vi demo.

---

## Chương 4. Triển khai hai kiến trúc và mở rộng

**Chủ trì:** TV2 / REP02 ghép; TV1 cung cấp phần P2P qua `contributions/p2p_implementation.md`; TV3 cung cấp Sequence diagram. **File:** `chapters/04_trien_khai_hai_kien_truc.md`

### 4.1 Kiến trúc P2P — Baseline 3 app

```
Client ──POST /registrations──► Academic (8001)
                                     │
                     ┌───────────────┤
                     ▼               ▼
                LMS (8002)    Finance (8003)
              POST /enrollments  POST /invoices
```

- **Thành phần trong Academic:** `p2p_client.py` — gọi trực tiếp LMS và Finance; mapping schema; bắt lỗi từng đích; không có trung gian.
- **Coupling:** Academic giữ URL cứng (hoặc qua config) của LMS và Finance.
- **Số quan hệ:** 2 (Academic→LMS, Academic→Finance).

### 4.2 Kiến trúc P2P — Mở rộng 4 app (thêm Notification)

- **Thay đổi khi thêm Notification (`ENABLE_NOTIFICATION=1`):**
  - Sửa `p2p_client.py` trong Academic: thêm lời gọi Notification.
  - Dùng URL/cờ Notification đã có từ baseline; thêm mapping và lời gọi trong p2p_client.py, bỏ chặn bốn app tại app.py.
  - **LMS/Finance không đổi code.**
- **Diff thực nghiệm EXTP:** Hai tệp backend Academic đổi; config/schema/event và service đích đã có từ baseline giữ nguyên. Xem docs/P2P_VS_HUB_CHANGE_DIFF.md.
- **Số quan hệ:** 3 (+Academic→Notification).

### 4.3 Kiến trúc Hub-and-Spoke — Baseline 3 app

```
Client ──POST /registrations──► Academic (8001)
                                     │
                           POST /events/register
                                     ▼
                                Hub (8000)
                           ┌─────────┴─────────┐
                           ▼                   ▼
                      LMS (8002)         Finance (8003)
                   POST /enrollments   POST /invoices
```

- **Thành phần trong Academic:** `hub_client.py` — gọi Hub duy nhất; không biết địa chỉ LMS/Finance.
- **Thành phần trong Hub:** mapper LMS/Finance, router, `record_delivery()` (TV3/LOG01).
- **Coupling:** Academic chỉ biết Hub URL.
- **Số quan hệ:** 3 (Academic→Hub, Hub→LMS, Hub→Finance).

### 4.4 Kiến trúc Hub — Mở rộng 4 app (EXTH đã ghép, cần ghép nội dung vào chương 4)

- **Thay đổi khi thêm Notification (`ENABLE_NOTIFICATION=1`):**
  - Sửa Hub router: thêm route Notification.
  - Thêm mapper Notification vào Hub.
  - **Academic, LMS, Finance không đổi code.**
- **Phạm vi thay đổi:** 1–2 file trong Hub, 1 service mới (Notification).
- **Số quan hệ:** 4 (+Hub→Notification).

### 4.5 Sequence Diagram — TV3 cung cấp

*(Điền sau khi TV3 hoàn thành REP03 — xem `docs/sequence/` hoặc nhúng hình tại đây sau khi có file)*

Diagram cần thể hiện:
1. Luồng thành công P2P (3 app) — TC-01.
2. Luồng thành công Hub (3 app) — TC-02.
3. Luồng lỗi một phần P2P (Finance dừng) — TC-06.
4. Luồng SPOF Hub (Hub dừng) — TC-05.

### 4.6 So sánh phạm vi thay đổi khi mở rộng

| Thành phần | P2P: 3→4 app | Hub: 3→4 app |
|---|---|---|
| Academic | ✏️ Sửa (thêm lời gọi Notification) | ✅ Không đổi |
| LMS | ✅ Không đổi | ✅ Không đổi |
| Finance | ✅ Không đổi | ✅ Không đổi |
| Hub | ➖ Không có | ✏️ Sửa (thêm route/mapper) |
| Notification (mới) | ➕ Thêm | ➕ Thêm |

*(Xác nhận bảng bằng diff thực tế TC-03/TC-04 sau khi chạy)*

---

## Chương 5. Kiểm thử, bằng chứng và so sánh

**Chủ trì:** TV3 / REP03 ghép; từng người cung cấp bằng chứng ca của mình. **File:** `chapters/05_kiem_thu_so_sanh.md`

### 5.1 Môi trường kiểm thử

| Mục | Giá trị (điền sau khi chạy) |
|---|---|
| Hệ điều hành | ___ |
| Python | ___ |
| Thư viện chính | ___ |
| Cổng sử dụng | 8000–8004 (theo contract) |
| Dữ liệu | `data/seed_data.json` v30/11/2026 |
| Cách reset | `python scripts/reset_demo.py` + khởi động lại |

### 5.2 Ma trận kết quả (tham chiếu `docs/TEST_MATRIX.md`)

*(Chép bảng kết quả thực nghiệm từ TEST_MATRIX.md mục 5 sau khi chạy)*

### 5.3 Đối soát dữ liệu theo ID

Với mỗi ca thành công, đối chiếu cùng `event_id` và `registration_id` trên:

| Hệ thống | Endpoint kiểm tra | Trường khớp |
|---|---|---|
| Academic | `GET /registrations?event_id=...` | `registration_id`, `integration_status` |
| LMS | `GET /enrollments?event_id=...` | `learner_code`, `class_id`, `enrollment_id` |
| Finance | `GET /invoices?event_id=...` | `payer_id`, `amount`, `invoice_id` |
| Notification | `GET /notifications?event_id=...` | `recipient`, `status=SIMULATED` |
| Hub | `GET /logs?event_id=...` | `target`, `status`, `http_status`, `duration_ms` |

### 5.4 Bảng quan hệ tích hợp thực tế

*(Điền sau khi đếm từ code/log thực tế — xem `report/connection_counts.md`)*

| Demo | Dự kiến P2P | Dự kiến Hub | Thực tế P2P | Thực tế Hub | Bằng chứng |
|---|:---:|:---:|---|---|---|
| 3 app | 2 | 3 | Chưa xác minh | Chưa xác minh | — |
| 4 app | 3 | 4 | Chưa xác minh | Chưa xác minh | — |

### 5.5 So sánh phạm vi sửa khi thêm Notification

*(Điền từ diff TC-03 vs TC-04 sau khi chạy)*

| Kiến trúc | File/hàm sửa | File/hàm thêm | App cũ phải sửa |
|---|---|---|---|
| P2P | `p2p_client.py` | `services/notification/` | Academic |
| Hub | Hub router/mapper | `services/notification/` | Không có |

### 5.6 Phân tích kịch bản lỗi

**TC-05 — Hub dừng (SPOF):**
- Academic nhận 503/FAILED trong ngân sách timeout.
- Không có bản ghi mới tại LMS/Finance/Notification.
- Kết luận: Hub là Single Point of Failure. Dừng Hub → toàn bộ luồng tích hợp bị chặn.

**TC-06/07 — Finance dừng (PARTIAL):**
- P2P: LMS và Notification nhận được; Finance thất bại; Academic trả 200/PARTIAL.
- Hub: Hub log hiển thị LMS/Notification SUCCESS + Finance FAILED; Academic trả 200/PARTIAL.
- Kết luận: Lỗi một phần Finance không lan rộng; dữ liệu LMS/Notification đã ghi không tự rollback.

**TC-08 — Idempotency:**
- Lần 1: 201 + bản ghi mới.
- Lần 2 (cùng payload): 200 + bản ghi cũ, DB không tăng.
- Lần 3 (đổi payload): 409 EVENT_CONFLICT.

### 5.7 OPT01 — Đo latency (tùy chọn)

*(Chỉ điền nếu nhóm thực hiện OPT01. Nếu không làm, xóa mục này, không để số ước tính.)*

- Phương pháp đo: ___
- Số lần đo mỗi scenario: ___
- Dữ liệu thô (ms): ___
- Giới hạn kết luận: Latency trong demo nhỏ, không đại diện cho môi trường sản xuất; không so sánh tuyệt đối hai kiến trúc chỉ từ số đo latency đơn lẻ.

---

## Chương 6. Kết luận, hạn chế và hướng cải tiến

**Chủ trì:** TV3 / REP03. **File:** `chapters/06_ket_luan.md`

### 6.1 Kết luận bám số liệu demo

*(Điền sau khi có bằng chứng TC-01–09)*

**Về số quan hệ tích hợp:**
- P2P (3-app): 2 quan hệ; (4-app): 3 quan hệ. Hub (3-app): 3 quan hệ; (4-app): 4 quan hệ.
- Hub có **nhiều quan hệ hơn** trong luồng một nguồn, nhưng mỗi quan hệ chỉ là giữa hai điểm liền kề — không có direct coupling Academic↔đích.

**Về coupling:**
- P2P: Academic phải biết địa chỉ ___ dịch vụ đích (điền sau khi đếm config).
- Hub: Academic chỉ biết Hub URL — coupling thấp hơn về mặt topology.

**Về phạm vi mở rộng:**
- P2P: Thêm Notification → phải sửa Academic. Mỗi đích mới = sửa nguồn.
- Hub: Thêm Notification → chỉ sửa Hub. Academic không đổi.

**Về khả năng quan sát:**
- Hub tập trung nhật ký tại `GET /logs`; P2P log nằm phân tán trong từng service.

### 6.2 Hạn chế của demo

- **HTTP đồng bộ:** Lời gọi tuần tự; không phản ánh khả năng song song hoặc bất đồng bộ thực tế.
- **Hub đơn lẻ:** Hub là SPOF — không có redundancy, không có fallback.
- **Không có replay/rollback tự động:** Trạng thái PARTIAL không tự đồng bộ sau khi tắt/bật lại service.
- **Quy mô giả lập nhỏ:** 5 sinh viên, 3 học phần — không đại diện cho tải thực tế.
- **Dữ liệu in-memory / SQLite:** Mất dữ liệu khi process khởi động lại (không có persistence thực sự).
- **Không có xác thực/phân quyền:** Demo bỏ qua auth hoàn toàn.

### 6.3 Hướng cải tiến (có điều kiện)

> [!NOTE]
> Các hướng dưới đây là **đề xuất kỹ thuật có điều kiện**, không phải tính năng đã triển khai.

| Hướng cải tiến | Điều kiện áp dụng | Giải pháp tham khảo |
|---|---|---|
| Idempotency đầy đủ | Khi replay/retry được bổ sung | Idempotency key + deduplication table |
| Replay có kiểm soát | Khi có yêu cầu eventual consistency | Outbox pattern + message queue |
| Hub High Availability | Khi Hub là SPOF không chấp nhận được | Hub cluster / load balancer |
| Bất đồng bộ | Khi latency tuần tự là vấn đề | Message broker (RabbitMQ, Kafka) |
| Observability | Khi cần tracing toàn luồng | Distributed tracing (OpenTelemetry) |

### 6.4 Khai báo công cụ AI

*(Điền trung thực — không nhận công cụ chưa sử dụng)*

| Công cụ | Mục đích sử dụng thực tế | Thành viên |
|---|---|---|
| ___ | ___ | ___ |

Nhóm đã tự kiểm tra bằng cách: *(điền cách nhóm đã làm, ví dụ: đọc code chéo, chạy lại từ đầu theo README, ...)*

---

## Phụ lục và kiểm tra trước nộp

### Phụ lục A — Danh sách sản phẩm nộp

| # | Sản phẩm | File/Thư mục | Trạng thái |
|---|---|---|---|
| 1 | Báo cáo | `report/BAO_CAO_CHU_DE_5.md` → PDF | Chưa hoàn thiện |
| 2 | Source code + seed data | `services/`, `hub/`, `data/seed_data.json` | Hai baseline, hai bản mở rộng và CMP01 đã kiểm tra; báo cáo cuối còn chờ |
| 3 | Hướng dẫn cài đặt/chạy lại | `README.md` + `docs/HUONG_DAN_BAT_DAU.md` | Đang soạn |
| 4 | Bằng chứng kiểm thử | `evidence/TC-01/` đến `TC-10/` | TC-01/02/03/04/06/08/09 đã có bằng chứng theo phạm vi; TC-05/07 và TC-10 toàn nhóm còn chờ |

### Phụ lục B — Checklist trước nộp cuối

- [ ] Tất cả ca bắt buộc TC-01–05, TC-09 có bằng chứng thực tế.
- [ ] Số liệu (quan hệ gọi, học phí, event_id) nhất quán giữa báo cáo, code và log.
- [ ] Sơ đồ khớp với code triển khai (không phải thiết kế mong muốn).
- [ ] README chạy lại được: TV3 cài sạch và xác nhận TC-10.
- [ ] Phân công và đóng góp thực tế (giờ làm) khớp với kế hoạch.
- [ ] Tài liệu tham khảo có nguồn trích dẫn.
- [ ] PDF không cắt hình/bảng; không còn "TODO" trong bản nộp.
- [ ] Không ghi trạng thái dự kiến như kết quả đã kiểm chứng.
- [ ] Mỗi thành viên trả lời được phần của nhau trong buổi bảo vệ.

---

## Tiến độ viết và điều kiện chốt nội dung

| Phần | Có thể viết ngay | Chờ bằng chứng trước khi chốt |
|---|---|---|
| Ch.1 Phạm vi / Mục tiêu | ✅ | Điều chỉnh giới hạn sau TC-10 |
| Ch.2 Lý thuyết / Tiêu chí | ✅ | Giữ nguyên nếu không đổi thiết kế |
| Ch.3 Thiết kế / Contract | ✅ (dựa API_CONTRACT.md) | Cập nhật nếu contract thay đổi |
| Ch.4 Sơ đồ baseline | ✅ (vẽ từ thiết kế) | Chốt sau TC-01/02 xác nhận |
| Ch.4 Phạm vi mở rộng | Khung bảng ngay | Điền số liệu sau TC-03/04 |
| Ch.5 Kết quả kiểm thử | ❌ | Sau khi có TC-01–09 |
| Ch.5 Bảng đối soát | ❌ | Sau khi có TC-01–02 |
| Ch.6 Kết luận số liệu | ❌ | Sau Ch.5 hoàn chỉnh |
| Ch.6 Hạn chế / Cải tiến | ✅ (khung) | Điều chỉnh sau thực nghiệm |
