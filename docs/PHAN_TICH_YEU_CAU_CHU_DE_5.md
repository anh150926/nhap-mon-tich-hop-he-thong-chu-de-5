# Phân Tích Yêu Cầu Bài Tập Lớn — Chủ Đề 05

**Học phần:** Nhập môn Tích hợp Hệ thống (`RIPT1305`)  
**Giảng viên hướng dẫn:** TS. Nguyễn Huy Trung  
**Chủ đề 05:** *So sánh kiến trúc Point-to-Point và Hub-and-Spoke trong EAI*

---

## 1. Yêu cầu chung bắt buộc (từ Hướng dẫn thực hiện)
1. **Mục đích & Phạm vi:**
   - Vận dụng kiến thức tích hợp dữ liệu, tích hợp ứng dụng, middleware, kiến trúc hệ thống và quy trình nghiệp vụ.
   - Ưu tiên **mô hình thử nghiệm nhỏ**, chạy lại được và chứng minh đúng nguyên lý (không yêu cầu hệ thống thương mại hoàn chỉnh).
   - Công nghệ gợi ý phù hợp: **Python (FastAPI/Flask) + SQLite/MySQL + Postman** (kèm script kiểm thử tự động `pytest`).
2. **Yêu cầu thực thi:**
   - Phải có **trao đổi dữ liệu / thông điệp thực tế** giữa các thành phần độc lập (chạy tiến trình riêng/cổng riêng, DB riêng), không chỉ là ảnh giao diện.
   - Phải kiểm thử **ít nhất 1 tình huống lỗi hoặc ngoại lệ**.
   - Dùng **100% dữ liệu giả lập** (không dùng thông tin sinh viên thật).
3. **Tổ chức & Liêm chính học thuật:**
   - **Từng thành viên** đều phải hiểu rõ sơ đồ kiến trúc, luồng dữ liệu và cơ chế tích hợp của toàn bộ demo.
   - Được phép dùng AI tham khảo lý thuyết, viết mã và gỡ lỗi, nhưng phải tự kiểm chứng, giải thích được giải pháp và **nêu ngắn gọn các công cụ AI đã sử dụng** trong báo cáo.
4. **4 sản phẩm nộp bắt buộc:**
   - `(1)` **Báo cáo** (mô tả bài toán, lý thuyết, kiến trúc & luồng dữ liệu, phân tích kết nối & nhận xét).
   - `(2)` **Mã nguồn / tệp cấu hình và dữ liệu giả lập**.
   - `(3)` **Hướng dẫn cài đặt, chạy lại demo** (`README.md`).
   - `(4)` **Bằng chứng kiểm thử và nhận xét kết quả**.

---

## 2. Yêu cầu đặc thù của Chủ đề 05

### 2.1 Kiến thức lý thuyết cần trình bày
- **Enterprise Application Integration (EAI):** Bản chất, động lực (giải quyết Data Silos & kết nối ứng dụng không đồng nhất).
- **Point-to-Point (P2P):** Cơ chế kết nối trực tiếp giữa các cặp ứng dụng.
- **Hub-and-Spoke:** Cơ chế kết nối tập trung qua Integration Hub (Message Router, Data Transformer, Centralized Logging).
- **5 tiêu chí so sánh bắt buộc:**
  1. **Mức độ phụ thuộc (Coupling):** Tight coupling (P2P) vs Loose coupling (Hub-and-Spoke).
  2. **Khả năng mở rộng (Scalability):** Số kết nối tăng theo cấp số nhân/bậc hai ở P2P vs tuyến tính ở Hub.
  3. **Chi phí tích hợp & bảo trì:** Chi phí ban đầu vs chi phí khi thêm/sửa hệ thống.
  4. **Quản trị tập trung (Centralized Governance & Monitoring):** Phân tán khó kiểm soát ở P2P vs log/route tập trung tại Hub.
  5. **Điểm lỗi tập trung (Single Point of Failure — SPOF):** Hub sập làm tê liệt toàn luồng tích hợp; cách khắc phục thực tế (HA Cluster, Load Balancer, Message Broker bất đồng bộ như RabbitMQ).

### 2.2 Bài toán & Dữ liệu giả lập 4 ứng dụng
Cùng chạy trên **1 luồng nghiệp vụ Đăng ký học phần**, cố ý thiết kế **schema đầu vào khác nhau** ở mỗi ứng dụng để làm nổi bật vai trò chuyển đổi dữ liệu (Data Transformation) của Hub:

| Dịch vụ | Port | Vai trò | Schema đầu vào đặc trưng | Endpoint chính |
|---|---|---|---|---|
| **Academic** | `:8001` | Khởi phát đăng ký học phần | `student_id`, `course_code`, `credits`, `semester` | `POST /registrations` |
| **LMS** | `:8002` | Ghi danh sinh viên vào lớp học | `learner_code`, `class_id`, `student_name` | `POST /enrollments` |
| **Finance** | `:8003` | Tính học phí & tạo hóa đơn | `payer_id`, `course_ref`, `amount = credits * unit_price` | `POST /invoices` |
| **Notification** *(mở rộng)* | `:8004` | Gửi thông báo xác nhận | `recipient`, `channel`, `message` | `POST /notify` |
| **Integration Hub** *(Cách 2)* | `:8000` | Định tuyến, chuyển đổi schema, ghi log tập trung | `event_type`, `payload` chuẩn từ Academic | `POST /events/register`, `GET /logs` |

### 2.3 Hai kiến trúc & Kịch bản kiểm thử bắt buộc

| STT | Kịch bản kiểm thử | Kết quả kỳ vọng cần ghi nhận |
|---|---|---|
| `TC-01` | **P2P (3 hệ thống):** Academic gọi trực tiếp LMS và Finance | Cả 3 DB đều có dữ liệu; Academic phải tự map schema của LMS và Finance; log rải rác. |
| `TC-02` | **Hub-and-Spoke (3 hệ thống):** Academic gửi 1 event lên Hub `:8000` | Hub chuyển đổi schema & định tuyến sang LMS + Finance; ghi log tập trung tại `hub_logs.db`. |
| `TC-03a` | **Mở rộng Notification trên P2P:** Bắt buộc sửa mã nguồn Academic (và/hoặc Finance) | Ghi nhận rõ file, hàm và số dòng code phải sửa ở Academic/Finance để nối tới `:8004/notify`. |
| `TC-03b` | **Mở rộng Notification trên Hub:** Chỉ sửa cấu hình/mapper trong Hub | **0 dòng code bị sửa** ở Academic, LMS, Finance; chỉ thêm route + transformer tại Hub. |
| `TC-04` | **Lỗi bắt buộc (SPOF):** Tạm ngừng Integration Hub `:8000` khi 4 app vẫn chạy | Academic báo lỗi kết nối Hub (`ConnectionRefused`/`503`), LMS/Finance/Notification không nhận được tin dù vẫn sống -> chứng minh SPOF. |
| `TC-05` | **Lỗi bổ sung (Tắt Finance `:8003`):** So sánh P2P vs Hub | Ở Hub, mở 1 endpoint/log duy nhất của Hub thấy ngay LMS thành công & Finance lỗi; ở P2P phải kiểm tra log từng ứng dụng. |

### 2.4 Bảng phân tích số kết nối (Thực tế vs Lý thuyết tổng quát)

| Quy mô hệ thống | P2P (Luồng 1 chiều từ Academic) | P2P (Lý thuyết đủ cặp $N(N-1)$ kết nối có hướng / $\frac{N(N-1)}{2}$ kênh) | Hub-and-Spoke (Kết nối tới Hub) | Thành phần phải sửa khi thêm hệ thống |
|---|---|---|---|---|
| **3 hệ thống** (Academic, LMS, Finance) | 2 kết nối (hoặc 3 nếu Finance -> LMS) | 3 kênh (6 kết nối có hướng) | **3 kết nối** (1 vào Hub, 2 từ Hub ra) | — |
| **4 hệ thống** (+ Notification) | 3 kết nối (hoặc 4–5 nếu đa nguồn) | 6 kênh (12 kết nối có hướng) | **4 kết nối** (+1 từ Hub ra Notification) | **P2P:** Sửa code Academic/Finance<br>**Hub:** Chỉ sửa cấu hình/adapter tại Hub |
| **Tổng quát $N$ hệ thống** | $N - 1$ (nếu 1 nguồn phát) | $O(N^2)$ | **$O(N)$** ($N$ kết nối) | **P2P:** Phân tán nhiều app<br>**Hub:** Tập trung 1 điểm |
