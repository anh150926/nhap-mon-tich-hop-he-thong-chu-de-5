# scripts

**Chủ trì:** TV3. **Mã việc:** RUN01, E2E00, CMP01, OPT01.

`analyze_plan.py` đã có và chỉ mô phỏng kế hoạch. `check_structure.py` kiểm tra tệp/cú pháp. Hai công cụ này không chạy demo nghiệp vụ.

`run_cluster.py`, `reset_demo.py`, `run_scenarios.py`, `compare_results.py`, `benchmark_compare.py` mới là khung: có `--help`, chạy thật sẽ báo NotImplementedError. Không có thao tác xóa DB/start server ẩn.

Profile là tên ngắn cho ARCH + ENABLE_NOTIFICATION + thư mục dữ liệu; cần chốt loader với TV1/CFG01. 3app dùng Notification=0; 4app dùng =1. Hub chỉ áp dụng cờ Notification tại Hub. Tránh dữ liệu ca trước bằng runtime và ID riêng.

Các tệp khung không chứng minh đầu việc đã hoàn thành. Contract chính nằm ở [API_CONTRACT.md](../docs/API_CONTRACT.md).
