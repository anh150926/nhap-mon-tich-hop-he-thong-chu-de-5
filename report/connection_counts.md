# Bảng đối chiếu số quan hệ tích hợp và HTTP request

**Chủ trì:** TV3 (`CMP01`) | **Kiểm tra chéo:** TV1
**Trạng thái:** Khung bảng đã chuẩn hóa; **chưa có số liệu nghiệm thu thực tế** (chờ hoàn tất `E2EP`, `E2EH`, `EXTP`, `EXTH`).

> [!IMPORTANT]
> Không biến số dự kiến từ thiết kế thành số đo thực nghiệm. Các cột **Thực tế triển khai** và **Bằng chứng** chỉ điền sau khi chạy đối soát qua API (`scripts/compare_results.py`) trên 4 cấu hình thật.

---

## 1. Bảng quan hệ tích hợp trong demo (một nguồn: Academic)

| Bản demo | Số ứng dụng nghiệp vụ (`N`) | Quan hệ P2P dự kiến | Quan hệ Hub dự kiến | Thực tế P2P | Thực tế Hub | Phiên bản / Bằng chứng |
|---|---:|---:|---:|---|---|---|
| **3 app** (Academic, LMS, Finance) | 3 | **2** (`Academic→LMS`, `Academic→Finance`) | **3** (`Academic→Hub`, `Hub→LMS`, `Hub→Finance`) | Chưa xác minh | Chưa xác minh | Chưa có (`TC-01`, `TC-02`) |
| **4 app** (+ Notification) | 4 | **3** (thêm `Academic→Notification`) | **4** (thêm `Hub→Notification`) | Chưa xác minh | Chưa xác minh | Chưa có (`TC-03`, `TC-04`) |

---

## 2. Tách biệt: Quan hệ tích hợp vs Số HTTP request nghiệp vụ

- **Quan hệ tích hợp (có hướng):** Số cặp gọi nghiệp vụ giữa các thành phần trong kiến trúc (P2P: 2 / 3; Hub: 3 / 4).
- **Số HTTP request nghiệp vụ cho 1 lượt đăng ký thành công (không retry):**
  - P2P 3-app: **2** request liên dịch vụ; P2P 4-app: **3** request liên dịch vụ.
  - Hub 3-app: **3** request liên dịch vụ (`1` Academic→Hub + `2` Hub→đích); Hub 4-app: **4** request liên dịch vụ (`1` Academic→Hub + `3` Hub→đích).
- **Các lời gọi bị loại khỏi số đếm nghiệp vụ:**
  1. Request từ client/Postman gọi vào `POST /registrations` của Academic.
  2. Các lời gọi `GET /health` kiểm tra trạng thái dịch vụ.
  3. Các lời gọi `GET` đọc dữ liệu để đối soát (`GET /registrations`, `GET /enrollments`, `GET /invoices`, `GET /notifications`, `GET /logs`).
  4. Phản hồi HTTP (response) và kết nối TCP nền.

---

## 3. Tách biệt: Demo một nguồn vs Mô hình lý thuyết đủ cặp

| Mô hình | Số ứng dụng (`N`) | Công thức P2P | Giá trị khi `N=3` / `N=4` | Công thức Hub | Giá trị khi `N=3` / `N=4` | Giả định áp dụng |
|---|---:|---|---:|---|---:|---|
| **Demo thực tế (1 nguồn)** | 3 hoặc 4 | `N - 1` (tuyến tính) | `2` / `3` | `N` (tuyến tính) | `3` / `4` | Chỉ Academic phát sự kiện; các đích không gọi chéo nhau. |
| **Lý thuyết đủ cặp (không hướng)** | `N` | `N(N - 1) / 2` (bậc hai) | `3` / `6` | `N` (tuyến tính) | `3` / `4` | Mọi cặp trong `N` ứng dụng nghiệp vụ đều cần trao đổi trực tiếp (không phải cấp số nhân). |
| **Lý thuyết đủ cặp (có hướng)** | `N` | `N(N - 1)` (bậc hai) | `6` / `12` | `2N` (tuyến tính) | `6` / `8` | Đếm riêng hai chiều gửi/nhận giữa các ứng dụng và Hub. |

*(Trong mọi công thức trên, `N` là số **ứng dụng nghiệp vụ**, không tính Hub, Postman hoặc script kiểm thử.)*

---

## 4. Lệnh đối soát qua API (TV3 / CMP01)

```powershell
# Chạy sau khi khởi động từng profile bằng scripts/run_cluster.py
python scripts/compare_results.py --profile p2p_3app
python scripts/compare_results.py --profile hub_3app
python scripts/compare_results.py --profile p2p_4app
python scripts/compare_results.py --profile hub_4app
```

Script chỉ đọc qua HTTP `GET` API của từng dịch vụ, không truy cập chéo SQLite DB.
