# Bắt đầu triển khai theo thành viên

Cập nhật 01/12/2026: Academic/config/client của TV1 và LMS/Hub của TV2 đã có code/test, TV3 đã bàn giao dữ liệu/ma trận/đề cương. Finance/Notification/logger và runner/E2E chung còn TODO. Có code không tự thay nghiệm thu/reviewer. Xem [bàn giao TV1](BAN_GIAO_TV1_20261201.md) để chạy phần hiện có.

## 1. Cả nhóm

Đọc README, API_CONTRACT, PHAN_CONG_CONG_BANG và DIEU_PHOI_CONG_VIEC. Chốt API01/CFG01 và lịch khả dụng trước khi code tích hợp. Bảng ưu tiên/phụ thuộc trong plan là nơi điều phối; folder không ép mọi người làm tuần tự.

Sau rà soát, dùng HUONG_DAN_GHEP_NOI.md để nạp cùng profile trong từng terminal và dùng các payload/ACK trong data/examples. Việc cần hoàn thiện đã có checklist riêng BO_SUNG_TV2.md và BO_SUNG_TV3.md, kèm evidence finding chưa sửa. Test suite xanh không xác nhận các finding đó đã được xử lý.

## 2. TV1

1. Chủ trì API01: chốt request/response, ID, trạng thái lỗi, interface logger và ví dụ JSON; TV2 xác nhận phía Hub/LMS ở M01, TV3 review chính. Sau đó chốt common/config.py, http_client.py, logger.py và cấu hình mẫu để bàn giao TV2/TV3.
2. Làm services/academic: schemas/repository/app, kiểm tra đăng ký và tạo event đủ dữ liệu.
3. Viết p2p_client/hub_client theo contract; TV2/TV3 có thể làm nhánh riêng song song. Không đặt công thức tiền trong Academic.
4. Tự viết test Academic/P2P; E2EP chạy thật và lưu baseline P2P trước EXTP. Thêm adapter Notification sau baseline, không dựng sẵn code rồi chỉ bật cờ làm bằng chứng.
5. Bản thảo chương 1–2, sơ đồ P2P và phần P2P gửi TV2 đã chuẩn bị tại report/chapters và report/contributions. Xem TIEN_DO_TV1_20261201.md; REP01 chốt cuối sau EXTP/CMP01. Đóng gói/chạy bản giải nén sau khi đủ điều kiện.

## 3. TV2

1. Xác nhận contract phía Hub/LMS và interface logger với TV1/TV3 ở M01; TV1 chủ trì ghi/chốt API01, TV3 review chính.
2. Làm services/lms và hub/app/router/transformers/routes. Mapper chỉ cần contract; không đợi router xong. Một người vẫn phải xếp thời gian riêng.
3. Ghép logger TV3, Academic client TV1 và dịch vụ thật trước E2EH.
4. Lưu baseline Hub rồi mới thêm route/mapper Notification ở EXTH; tự viết test Hub/mở rộng/lỗi Hub/Finance.
5. Viết chương 3–4, nhận phần P2P TV1; chốt môi trường và câu hỏi bảo vệ. Review chính ACA01, CLI01 và REP03 theo kế hoạch; tập trung nghiệp vụ/ID, timeout/trạng thái và sequence khớp evidence.

## 4. TV3

1. Điền seed/test_cases giả lập; ví dụ dưới data/examples không phải seed hoàn chỉnh.
2. Làm Finance/billing, Notification mock và Hub logger; giữ code theo đúng tệp phụ trách.
3. Làm runner/reset/fixture/đối soát; runner không đọc chéo DB ứng dụng khác và reset đúng phạm vi.
4. Viết test Finance/Notification/logger/nhận lặp. Hai bạn tự viết E2E nhánh mình; TV3 ghép khung, không làm thay toàn bộ.
5. Tổng hợp README, chương 5–6, evidence và báo cáo; chỉ điền số liệu thật.

## 5. Kiểm tra khung đã dùng được

Chạy PowerShell tại thư mục dự án:

```powershell
python scripts/check_structure.py
python -m unittest discover -s tests -p test_plan_schedule.py -v
python scripts/run_cluster.py --help
```

Lệnh đầu chỉ kiểm tra cấu trúc/cú pháp. Lệnh thứ hai chạy 7 test mô hình lịch. Lệnh cuối chỉ xem trợ giúp runner chung. Chạy backend và kiểm tra API theo bàn giao TV1; chưa coi HTTP smoke thiếu Finance là bằng chứng baseline TC-01/02 hoặc lỗi bốn app TC-06/07.

## 6. Bàn giao

Sửa module của mình, cập nhật test và hướng dẫn cục bộ; khi đổi API, báo các bên dùng. Tạo bằng chứng dưới evidence/TC-xx sau khi chạy thật. File runtime không đưa vào Git; log nộp bài dùng TXT/JSON/ảnh. Khung báo cáo chia chapter để tránh cùng sửa bản tổng. Không tự commit/push trong lần tạo khung này.
