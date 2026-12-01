# Thư mục Dữ liệu (data)

**Chủ trì:** TV3. **Mã việc:** DAT01. **Kiểm tra chéo:** TV2.

Thư mục này chứa toàn bộ dữ liệu giả lập (seed data) và tập ca kiểm thử (test cases) dùng chung cho cả hai kiến trúc **Point-to-Point (P2P)** và **Hub-and-Spoke**, tuân thủ chặt chẽ theo [API_CONTRACT.md](../docs/API_CONTRACT.md).

---

## 1. Dữ liệu giả lập: `seed_data.json`

Bộ dữ liệu 100% giả lập với định danh ổn định, tên mẫu và email domain `.example`:

- **Sinh viên (`students` - 5 sinh viên):**
  - `SV001`: Sinh viên giả lập 01 (`sv01@demo.example`), Khoa Hệ thống Thông tin (K21).
  - `SV002`: Sinh viên giả lập 02 (`sv02@demo.example`), Khoa Công nghệ Thông tin (K21).
  - `SV003`: Sinh viên giả lập 03 (`sv03@demo.example`), Khoa Khoa học Máy tính (K22).
  - `SV004`: Sinh viên giả lập 04 (`sv04@demo.example`), Khoa Mạng máy tính & ATTT (K22).
  - `SV005`: Sinh viên giả lập 05 (`sv05@demo.example`), Khoa Kỹ thuật Phần mềm (K23).
  *(Academic dùng `student_id`, `student_name`, `email`/`notification_recipient`).*

- **Học phần (`courses` - 3 học phần):**
  - `THHT01`: Nhập môn Tích hợp Hệ thống (3 tín chỉ).
  - `THHT02`: Kiến trúc Hướng Dịch vụ (3 tín chỉ).
  - `THHT03`: Hệ thống Phân tán (4 tín chỉ).
  *(Academic quản lý mã học phần, tên và số tín chỉ).*

- **Đơn giá học phí (`tuition_rates`):**
  - Quản lý độc lập bởi Finance, tra cứu theo `course_code` (hoặc `course_ref`) và `semester`.
  - Học kỳ `2026-1`:
    - `THHT01`: 500.000 VND / tín chỉ (3 TC $\rightarrow$ 1.500.000 VND).
    - `THHT02`: 500.000 VND / tín chỉ (3 TC $\rightarrow$ 1.500.000 VND).
    - `THHT03`: 550.000 VND / tín chỉ (4 TC $\rightarrow$ 2.200.000 VND).
  - Học kỳ `2026-2`: Đã cấu hình tương ứng sẵn sàng mở rộng.

---

## 2. Dữ liệu kiểm thử: `test_cases.json`

Gồm 3 nhóm ca kiểm thử phục vụ toàn bộ ma trận test (TC-01 đến TC-10):

1. **`valid_registrations` (5 ca):**
   - Các ca đăng ký hợp lệ từ `TC-VALID-01` đến `TC-VALID-05`.
   - `TC-VALID-01` (SV001 + THHT01, 3 TC, 1.500.000 VND) là ca chuẩn cho baseline TC-01 (P2P), TC-02 (Hub), TC-03 (P2P mở rộng Notification), TC-04 (Hub mở rộng Notification).
   - `TC-VALID-03` (SV003 + THHT03, 4 TC, 2.200.000 VND) kiểm chứng công thức học phí khác đơn giá.
2. **`invalid_registrations` (6 ca):**
   - `TC-INVALID-01`: Mã sinh viên không tồn tại (`SV999`).
   - `TC-INVALID-02`: Mã học phần không tồn tại (`KHONG_TON_TAI`).
   - `TC-INVALID-03`: Học kỳ nằm ngoài danh mục mở đăng ký tại Academic (`2099-9`).
   - `TC-INVALID-04`: Thiếu trường bắt buộc `student_id`.
   - `TC-INVALID-05`: Thiếu trường bắt buộc `course_code`.
   - `TC-INVALID-06`: Payload rỗng `{}`.
   *(Tất cả trả về HTTP `422 VALIDATION_ERROR`, không gọi sang các dịch vụ tích hợp).*
3. **`duplicate_registrations` (2 ca):**
   - `TC-DUP-01`: Đăng ký trùng nghiệp vụ tại Academic (cùng `student_id`, `course_code`, `semester`) $\rightarrow$ trả về HTTP `409 REGISTRATION_EXISTS`, không phát lại sự kiện sang các downstream (phục vụ TC-09).
   - `TC-DUP-02`: Kiểm chứng tính bất biến (Idempotency) tại các dịch vụ đích (LMS, Finance, Notification) khi gửi lại cùng `event_id` (phục vụ TC-08).

---

## 3. Thư mục `examples/`

Chứa payload tĩnh tham khảo trích xuất từ [API_CONTRACT.md](../docs/API_CONTRACT.md):
- `registration_request.json`: Payload gửi lên Academic `POST /registrations`.
- `academic_event.json`: Sự kiện chuẩn phát ra từ Academic gửi tới Hub `POST /events/register`.
