# scripts

**Chủ trì:** TV3. **Mã việc:** RUN01, E2E00, CMP01, OPT01.

`analyze_plan.py` tổng hợp phụ thuộc và tiến độ từ kế hoạch, không yêu cầu ước lượng giờ làm. `check_structure.py` kiểm tra tệp/cú pháp. Hai công cụ này không chạy demo nghiệp vụ.

`run_cluster.py`, `reset_demo.py` và `run_scenarios.py` thực thi RUN01/E2E00: start/stop cụm 3-app, reset DB profile được chọn, và chạy smoke P2P/Hub tuần tự. Xem [hướng dẫn E2E00](../docs/E2E00.md). `compare_results.py` đã triển khai và review CMP01 qua bốn cấu hình; `benchmark_compare.py` là khung OPT01 tùy chọn.

Profile là tên ngắn cho ARCH + ENABLE_NOTIFICATION + thư mục dữ liệu; cần chốt loader với TV1/CFG01. 3app dùng Notification=0; 4app dùng =1. Hub chỉ áp dụng cờ Notification tại Hub. Tránh dữ liệu ca trước bằng runtime và ID riêng.

Các tệp khung không chứng minh đầu việc đã hoàn thành. Contract chính nằm ở [API_CONTRACT.md](../docs/API_CONTRACT.md).
