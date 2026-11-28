# Bài Tập Lớn — Nhập Môn Tích Hợp Hệ Thống (RIPT1305)
## Chủ đề 05: So sánh kiến trúc Point-to-Point và Hub-and-Spoke trong EAI

- **Thời gian thực hiện:** `28/11/2026` → `08/12/2026`
- **Quy mô nhóm:** 3 sinh viên (`TV1 - Nhóm trưởng`, `TV2`, `TV3`)
- **Link đăng ký chủ đề (nhắc nhóm trưởng điền sớm):** https://forms.gle/dAgbeoGXz3dBVdDK7

---

## 1. Mục tiêu đề tài
Xây dựng mô hình thử nghiệm gọn nhẹ, chạy lại được trên cùng **1 luồng nghiệp vụ đăng ký học phần** qua hai kiến trúc tích hợp:
1. **Point-to-Point (P2P):** Các ứng dụng kết nối và chuyển đổi dữ liệu trực tiếp cho nhau.
2. **Hub-and-Spoke:** Giao tiếp tập trung thông qua **Integration Hub** đảm nhiệm *Routing*, *Data Transformation* và *Centralized Logging*.

Mô phỏng và kiểm chứng thực nghiệm:
- **Mở rộng hệ thống:** Kết nối thêm dịch vụ **Notification** (`:8004`) và chỉ rõ chính xác thành phần/tệp/dòng mã phải thay đổi ở từng kiến trúc.
- **Tình huống lỗi bắt buộc (SPOF):** Tạm ngừng **Integration Hub** (`:8000`) để quan sát tác động lên toàn bộ luồng nghiệp vụ.
- **Tình huống lỗi bổ sung:** Tạm ngừng dịch vụ đích **Finance** (`:8003`) để đối chiếu khả năng giám sát log tập trung vs log phân tán.

---

## 2. Kiến trúc hệ thống & Cổng dịch vụ dự kiến

| Thành phần | Cổng | DB độc lập | Phụ trách chính |
|---|---|---|---|
| **Integration Hub** | `:8000` | `hub_logs.db` | TV1 (Router & Log) + TV2 (Transformers & Notif route) |
| **Academic Service** | `:8001` | `academic.db` | TV1 (Service + P2P 3-app) + TV2 (Hub Client) + TV3 (P2P+Notif diff) |
| **LMS Service** | `:8002` | `lms.db` | TV2 |
| **Finance Service** | `:8003` | `finance.db` | TV3 |
| **Notification Service** | `:8004` | `notification.db` | TV3 |

---

## 3. Cấu trúc thư mục dự án

```text
.
├── plan/
│   ├── IMPLEMENTATION_PLAN.xlsx    # Bảng kế hoạch chi tiết 28/11 -> 08/12 (Excel chuẩn)
│   ├── IMPLEMENTATION_PLAN.csv     # Bản CSV UTF-8 BOM (import Google Sheets/Excel)
│   └── IMPLEMENTATION_PLAN.md      # Bản Markdown xem trực tiếp trên GitHub
├── docs/
│   ├── PHAN_TICH_YEU_CAU_CHU_DE_5.md
│   ├── PHAN_CONG_CONG_BANG.md
│   └── diagrams/                   # Sơ đồ kiến trúc P2P, Hub-and-Spoke, Sequence Diagram
├── common/                         # Config, Logger, HTTP client dùng chung
├── data/                           # Dữ liệu giả lập (sinh viên, môn học, đơn giá tín chỉ)
├── services/
│   ├── academic/                   # Academic Service (:8001)
│   ├── lms/                        # LMS Service (:8002)
│   ├── finance/                    # Finance Service (:8003)
│   └── notification/               # Notification Service (:8004)
├── hub/                            # Integration Hub (:8000)
├── scripts/                        # Script chạy cụm & đo đạc/đối soát
├── tests/                          # Unit tests & E2E tests
├── postman/                        # Postman Collection (P2P & Hub-and-Spoke)
├── evidence/                       # Ảnh chụp, log & bằng chứng kiểm thử
└── report/                         # Báo cáo học thuật cuối kỳ (.md / .docx / .pdf)
```

---

## 4. Quy trình làm việc nhóm trên Git (Bắt buộc)
1. **Không push trực tiếp tính năng lên `main`** (trừ khởi tạo/chốt tag bởi Nhóm trưởng).
2. Mỗi đầu việc tạo nhánh theo quy ước:
   - `feat/<ten-tinh-nang>` (ví dụ: `feat/service-academic`, `feat/hub-transform`, `feat/p2p-notification`)
   - `test/<ten-test>` (ví dụ: `test/e2e-scenarios`)
   - `docs/<ten-tai-lieu>` (ví dụ: `docs/report-part1`)
3. **Pull Request & Review chéo:** Mỗi PR cần tối thiểu 1 thành viên khác kiểm tra chạy thử trước khi merge vào `main`.
4. Chi tiết phân công bình đẳng 1:1:1 xem tại [docs/PHAN_CONG_CONG_BANG.md](docs/PHAN_CONG_CONG_BANG.md) và [plan/IMPLEMENTATION_PLAN.md](plan/IMPLEMENTATION_PLAN.md).

---

## 5. Tài liệu kế hoạch nhanh
- Kế hoạch chi tiết dạng bảng Excel: `plan/IMPLEMENTATION_PLAN.xlsx`
- Phân tích yêu cầu đề bài: `docs/PHAN_TICH_YEU_CAU_CHU_DE_5.md`
- Phân công công bằng cho 3 thành viên: `docs/PHAN_CONG_CONG_BANG.md`
