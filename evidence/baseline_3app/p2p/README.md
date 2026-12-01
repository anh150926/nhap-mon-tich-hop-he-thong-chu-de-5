# Baseline P2P ba ứng dụng — TV1/E2EP

[Gói chạy 01/12/2026](20261201_tv1/run.json): 6 test E2EP đạt, Newman 20 request/20 assertion đạt; chờ TV3 review và ghép fixture E2E00 chung. Source nền 506876d + thay đổi chưa commit được đóng băng trong source_snapshot.zip, danh sách hash trong run.json.

Ba app chạy thành ba OS process/DB riêng; đối soát qua GET, không đọc chéo DB. Baseline có ba học phần; 3 tín chỉ × 500000 = 1500000 VND và 4 × 550000 = 2200000 VND. Có restart, input sai/trùng và ca thiếu giá Finance. 2 quan hệ Academic→LMS/Finance. Không có Notification adapter trước EXTP.

Mỗi ca có request/response/before/after/case.json/logs.txt và cleanup xác nhận các tiến trình test đã thoát. pytest.xml là 6 test E2EP; full_suite.xml là 139 test toàn repo; newman.json/txt là lần chạy collection thật. Harness riêng thuộc TV1, không xác nhận RUN01/E2E00 đã đạt.

Chạy lại `python tests/run_p2p_baseline.py`: tạo thư mục mới theo thời gian; dùng --newman-cli/--node nếu Newman không nằm trong PATH. Không ghi đè baseline này trước khi mở rộng; mọi nghiệm thu reviewer được bổ sung riêng và không sửa số liệu đã thu.
