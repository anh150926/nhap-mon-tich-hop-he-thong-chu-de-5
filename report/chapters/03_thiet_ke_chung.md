# Chương 3. Thiết kế chung — nghiệp vụ, dữ liệu và contract

**Chủ trì:** TV2 (`REP02`) — TV3 cung cấp phần dữ liệu, cả nhóm cung cấp phần dịch vụ.  
**Trạng thái:** Đã rà soát và đối chiếu khớp với `docs/API_CONTRACT.md`, mã nguồn triển khai và kết quả kiểm thử `E2EH`, `EXTH`, `FAILH` (`TC-05`, `TC-07`).

---

## 3.1. Nghiệp vụ chung

Hệ thống mô phỏng luồng đồng bộ nghiệp vụ đăng ký học phần từ ứng dụng nguồn **Academic** sang các dịch vụ vệ tinh (**LMS**, **Finance**, và **Notification** ở giai đoạn mở rộng 4 ứng dụng), dùng chung cho cả hai kiến trúc Point-to-Point (`ARCH=P2P`) và Hub-and-Spoke (`ARCH=HUB`):

1. **Tiếp nhận và xác thực (`Academic` — cổng `8001`):** Client gửi `POST /registrations` với `student_id`, `course_code`, `semester`. `Academic` kiểm tra hợp lệ theo danh mục riêng (`students`, `courses`, `semesters`) và chặn đăng ký trùng trên bộ ba `(student_id, course_code, semester)`.
2. **Lưu giao dịch gốc (`PENDING`):** `Academic` sinh `registration_id` và `event_id` (UUID v4), lưu bản ghi trạng thái `PENDING` vào `academic.db` bằng transaction `BEGIN IMMEDIATE` trước khi phát sự kiện `COURSE_REGISTERED`.
3. **Đồng bộ sang các ứng dụng đích:**
   - **LMS (cổng `8002`):** Ghi danh sinh viên vào lớp học phần (`status = ENROLLED`).
   - **Finance (cổng `8003`):** Tra cứu đơn giá riêng, tính học phí (VND) và phát hành hóa đơn (`status = CREATED`).
   - **Notification (cổng `8004`, khi `ENABLE_NOTIFICATION=1`):** Gửi thông báo xác nhận giả lập qua kênh `mock` (`status = SIMULATED`).
4. **Cập nhật trạng thái tích hợp:** `Academic` lưu kết quả cuối cùng (`SUCCESS`, `PARTIAL`, hoặc `FAILED`) kèm mảng `deliveries` ghi nhận trạng thái từng đích. Riêng ở chế độ `ARCH=HUB`, nếu `Integration Hub` dừng hoặc không phản hồi trong ngưỡng `8s` (`TC-05`), `Academic` ghi nhận `FAILED` (`target: "hub"`), trả HTTP `503`, và không phát sinh bản ghi mới tại các dịch vụ đích.

| Thành phần | Cổng | Vai trò nghiệp vụ | Dữ liệu SQLite riêng |
|---|:---:|---|---|
| **Academic** | `8001` | Ứng dụng nguồn; xác thực danh mục, lưu `PENDING`, gọi `p2p_client` hoặc `hub_client` | `academic.db` (`students`, `courses`, `semesters`, `registrations`) |
| **Integration Hub** | `8000` | Chỉ chạy ở `ARCH=HUB`; tiếp nhận sự kiện chuẩn, định tuyến, ánh xạ schema và ghi log tập trung (là điểm lỗi đơn — SPOF nếu dừng) | `hub_logs.db` (nhật ký điều phối) |
| **LMS** | `8002` | Ghi danh sinh viên vào lớp học | `lms.db` (`enrollments`) |
| **Finance** | `8003` | Quản lý đơn giá và tạo hóa đơn học phí | `finance.db` (`invoices`); đơn giá đọc từ seed JSON của Finance |
| **Notification** | `8004` | Gửi thông báo giả lập (bật khi `ENABLE_NOTIFICATION=1` ở cấu hình 4 app `p2p_4app`/`hub_4app`) | `notification.db` (`notifications`) |

---

## 3.2. Dữ liệu seed (tham chiếu `data/seed_data.json`)

Toàn bộ dữ liệu trong hệ thống là **100% giả lập**, tách biệt cơ sở dữ liệu SQLite theo từng dịch vụ và từng profile chạy thử (`p2p_3app`, `hub_3app`, `p2p_4app`, `hub_4app` qua `common/Set-DemoProfile.ps1`). Không dịch vụ nào được truy cập chéo tệp `.db` của dịch vụ khác.

| Thực thể | Số lượng | Ghi chú |
|---|:---:|---|
| Sinh viên | 5 (`SV001`–`SV005`) | Tên giả lập, email/người nhận dùng miền `@demo.example` |
| Học phần | 3 (`THHT01`–`THHT03`) | 3 tín chỉ (`THHT01`, `THHT02`) và 4 tín chỉ (`THHT03`) |
| Đơn giá | 6 bản ghi (3 môn × 2 kỳ `2026-1`, `2026-2`) | Chỉ `Finance` sở hữu; `500.000`–`550.000 VND`/tín chỉ |

- **Nguyên tắc tách biệt sở hữu tài chính:** `Academic` chỉ quản lý số tín chỉ (`credits`), không giữ đơn giá; `Hub` chỉ định tuyến và chuyển đổi bản tin. `Finance` độc lập tính học phí theo công thức:
  $$\text{amount} = \text{credits} \times \text{unit\_price} \quad (\text{số nguyên VND})$$
- **Ví dụ chuẩn (`TC-VALID-01`, dùng cho baseline `TC-01`/`TC-02`):** `SV001` đăng ký `THHT01` kỳ `2026-1` → `3 tín chỉ × 500.000 VND = 1.500.000 VND`.

---

## 3.3. API Contract tóm tắt (nguồn: `docs/API_CONTRACT.md`)

| Endpoint | Vai trò | Mã thành công | Mã lỗi chính |
|---|---|:---:|---|
| Academic `POST /registrations` | Tiếp nhận đăng ký, điều phối tích hợp | `201` (`SUCCESS`) / `200` (`PARTIAL`) | `422`, `409`, `502`, `503` |
| LMS `POST /enrollments` | Ghi danh lớp học phần | `201` (mới) / `200` (lặp) | `422`, `409` (`EVENT_CONFLICT`) |
| Finance `POST /invoices` | Tính học phí và tạo hóa đơn | `201` (mới) / `200` (lặp) | `422` (`PRICE_NOT_FOUND`), `409` |
| Notification `POST /notify` | Gửi thông báo giả lập (`mock`) | `201` (mới) / `200` (lặp) | `422`, `409` |
| Hub `POST /events/register` | Nhận sự kiện chuẩn từ Academic | `200` (`SUCCESS`/`PARTIAL`) | `422`, `502` (mọi đích thất bại) |

- **Đầu vào tối thiểu tại `Academic` (`POST /registrations`):** Chỉ nhận `student_id`, `course_code`, `semester`; chặn mọi trường thừa (như `credits`, `unit_price`) bằng `422 VALIDATION_ERROR`.
- **Sự kiện chuẩn `COURSE_REGISTERED`:** Gồm `event_id`, `event_type`, `registration_id`, `occurred_at` (ISO-8601 UTC) và `payload` (`student_id`, `student_name`, `course_code`, `credits`, `semester`, `notification_recipient`). Trường `notification_recipient` bắt buộc có mặt ngay từ bản baseline 3 ứng dụng để giữ hợp đồng ổn định khi mở rộng `Notification`.

---

## 3.4. Mapping schema

Mỗi dịch vụ đích dùng tên trường nghiệp vụ riêng; tầng tích hợp (`p2p_client.py` ở P2P hoặc `hub/transformers.py` ở Hub) chịu trách nhiệm chuyển đổi từ sự kiện chuẩn `COURSE_REGISTERED`:

| Trường nguồn (Academic event) | Trường đích LMS (`POST /enrollments`) | Trường đích Finance (`POST /invoices`) | Trường đích Notification (`POST /notify`) |
|---|---|---|---|
| `student_id` | `learner_code` | `payer_id` | — |
| `student_name` | `full_name` | — | — |
| `course_code` | `class_id` | `course_ref` | — |
| `credits` | — | `credits` | — |
| `semester` | `semester` | `semester` | Đưa vào `content`, không gửi trường semester riêng |
| `notification_recipient` | — | — | `recipient` |
| Nội dung từ course_code/kỳ; hằng `mock` | — | — | `content`; `channel=mock` |
| `event_id`, `registration_id` | Giữ nguyên | Giữ nguyên | Giữ nguyên |

---

## 3.5. Quy tắc tích hợp chung

- **Trạng thái tổng hợp (`integration_status`):**
  - **`SUCCESS`:** Tất cả các đích được bật đều trả kết quả hợp lệ (Hub trả `200`, Academic trả `201`).
  - **`PARTIAL`:** Có ít nhất một đích thành công và ít nhất một đích thất bại (Hub trả `200`, Academic trả `200`); lỗi ở một đích (ví dụ `Finance` dừng trong `TC-07`) không chặn và không rollback các đích còn lại.
  - **`FAILED`:** Tất cả các đích đều thất bại (`502`), hoặc `Academic` không kết nối được `Hub` ở chế độ `ARCH=HUB` (`503`, `target: "hub"` — kiểm chứng ở `TC-05`).
- **Kiểm tra phản hồi xác nhận (ACK):** Phản hồi `2xx` chỉ được tính là `SUCCESS` khi thân JSON khớp `event_id`, `registration_id`, có mã bản ghi không rỗng (`enrollment_id`, `invoice_id`, `notification_id`) và đúng trạng thái nghiệp vụ; nếu sai đánh dấu `FAILED` với mã `INVALID_RESPONSE`.
- **Chống trùng lặp (Idempotency) hai tầng:**
  - Tại `Academic` (`TC-09`): Trùng `(student_id, course_code, semester)` trả `409 REGISTRATION_EXISTS` kèm ID cũ, không phát lại sự kiện.
  - Tại dịch vụ đích (`TC-08`): Cùng `event_id` + cùng payload → `200` + bản ghi cũ (không tăng số dòng DB); cùng `event_id` khác payload hoặc trùng `registration_id` khác `event_id` → `409 EVENT_CONFLICT`.
- **Timeout và chính sách HTTP:** Timeout `2s` cho mỗi lời gọi đích (`TARGET_TIMEOUT_SECONDS`, `HUB_TARGET_TIMEOUT`); `Academic` đặt connect/read timeout `8s` cho lời gọi `Hub` (`HUB_TIMEOUT_SECONDS >= 3 * target + 1`). Đây là timeout connect/read của thư viện, không phải cận trên tuyệt đối cho toàn giao dịch. Tắt chuyển hướng (`allow_redirects=False`). Khi dịch vụ bị dừng (`Hub` hoặc `Finance`) được khởi động lại, hệ thống **không tự retry, không tự gửi bù (replay) và không tự rollback** các giao dịch đã ghi nhận trong phạm vi demo.

---

## Hình, bảng, nguồn và bằng chứng

- **Sơ đồ kiến trúc Hub đã kiểm chứng:** `docs/diagrams/arch_hub_3app_verified.svg/.png` (baseline 3 app) và `docs/diagrams/arch_hub_4app_verified.svg/.png` (mở rộng 4 app).
- **Bảng đã đưa vào chương:** Bảng thành phần ứng dụng (3.1), bảng dữ liệu seed (3.2), bảng tóm tắt API Contract (3.3), bảng mapping schema (3.4).
- **Nguồn nội bộ và bằng chứng đối chiếu:** `docs/API_CONTRACT.md`, `report/DE_CUONG_BAO_CAO.md`, `data/seed_data.json`, `data/test_cases.json`, `common/config.py`, `common/http_client.py`, `services/academic/*`, `hub/*`, `services/lms/*`, cùng bằng chứng nghiệm thu `evidence/TC-05` và `evidence/TC-07`.
