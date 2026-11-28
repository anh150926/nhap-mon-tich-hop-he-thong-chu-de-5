# Nguyên Tắc Phân Công Công Bằng 1:1:1 Cho 3 Thành Viên

## 1. Tại sao không chia kiểu "1 người code App – 1 người code Tích hợp – 1 người chỉ làm Báo cáo"?
Nếu chia theo vai trò tách rời như tài liệu tham khảo ban đầu:
- Người làm báo cáo/Postman gần như không viết code backend hay code tích hợp, dẫn đến thiếu hụt trải nghiệm thực tế và bất lợi khi vấn đáp.
- Người làm tích hợp phải gánh gần như toàn bộ phần lõi khó nhất của môn học (cả P2P lẫn Hub + Docker/README).
- Không đảm bảo yêu cầu của giảng viên: *"từng thành viên cần hiểu sơ đồ kiến trúc, luồng dữ liệu và cơ chế tích hợp của toàn bộ demo"*.

## 2. Giải pháp phân chia "Đối xứng 3 chiều" (Mỗi người = 8 việc riêng + 5 mốc nhóm)
Mỗi thành viên trong nhóm đều trực tiếp tham gia **đủ 4 mảng**:
1. **Xây dựng ứng dụng độc lập + Database + Unit Test**
2. **Lập trình tích hợp (P2P hoặc Hub-and-Spoke) + Đánh giá mở rộng Notification**
3. **Viết test/Postman + Chạy thực nghiệm + Thu thập bằng chứng**
4. **Vẽ 1 sơ đồ kiến trúc/luồng + Viết 2 chương Báo cáo học thuật**

### Bảng đối chiếu khối lượng giữa 3 thành viên

| Mảng công việc | TV1 (Nhóm trưởng) | TV2 | TV3 |
|---|---|---|---|
| **Khởi tạo & Hạ tầng chung** | Repo GitHub, đăng ký Form CĐ5, module `common/` & script `run_cluster.py` | Bộ `API_CONTRACT.md` (schema lệch chuẩn) & `data/seed_data.json` | Khung Báo cáo, ma trận test & khung Postman Collection |
| **Ứng dụng độc lập (DB riêng + Unit Test)** | **Academic Service** (`:8001`) | **LMS Service** (`:8002`) | **Finance Service** (`:8003`) & **Notification Service** (`:8004`) |
| **Tích hợp P2P & Hub-and-Spoke** | **P2P Core (3 app)** + **Integration Hub Core (`:8000` Router & Log)** | **Hub Transformers** + **Academic Hub Client** + **Mở rộng Notification trên Hub** | **Mở rộng Notification trên P2P** (ghi nhận diff code) + **Script benchmark đối soát 4 DB** |
| **Kiểm thử & Bằng chứng** | Test & bằng chứng **P2P 3 app** + **Tắt Hub (SPOF)** | **Postman Hub** + Test & bằng chứng **Hub 3 app / Hub+Notif / Tắt Finance trên Hub** | **Postman P2P** + **E2E pytest tự động** + Test & bằng chứng **P2P+Notif / Tắt Finance trên P2P** |
| **Sơ đồ & Báo cáo** | Sơ đồ **P2P** + **Chương 1–2** + Tag/Đóng gói nộp | Sơ đồ **Hub-and-Spoke** + **Chương 3–4** + **`README.md` hoàn chỉnh** | **Sequence Diagram** + **Chương 5–6** (bảng kết nối, nhận xét, mục AI) |
| **Tổng đầu việc cá nhân** | **8 việc riêng** (7 High, 1 Medium) | **8 việc riêng** (6 High, 2 Medium) | **8 việc riêng** (6 High, 2 Medium) |
| **Đầu việc nhóm (`ALL`)** | **5 mốc chung** | **5 mốc chung** | **5 mốc chung** |

## 3. Cơ chế Cross-check & Tập dượt vấn đáp chéo
- **Ngày 06/12 (Cross-check cài đặt sạch):**
  - `TV1` chạy lại từ đầu theo `README.md` do `TV2` viết.
  - `TV2` chạy kiểm tra bộ test P2P do `TV3` viết.
  - `TV3` chạy kịch bản tắt Hub SPOF do `TV1` phụ trách.
- **Ngày 08/12 (Vấn đáp chéo nội bộ):**
  - Mỗi thành viên phải giải thích được phần code của 2 bạn còn lại trước khi nộp bài.
