# Kiểm thử và bằng chứng theo phạm vi

Hiện có 162 test đạt, không failure/error/skip; 1 cảnh báo deprecation TestClient. [JUnit mới](../evidence/tv1_final_review/20261201/full_suite.xml). Đây không phải tất cả test E2E; suite gồm unit/mock/API/HTTP và mô hình lịch.

- TV1: Academic/common/client và test_handoff_contract; test_academic_http là smoke lỗi cũ. test_e2e_p2p có 6 ca ba process thật; test_e2e_p2p_extension có 4 ca bốn app, gồm TC-03/06 và lỗi riêng LMS/Notification.
- test_p2p_runner có 6 regression test controller với kết quả con giả, không tính là bằng chứng nghiệp vụ. test_package_submission có 4 ca đóng gói.
- p2p_support.py chỉ phục vụ test TV1, khởi động theo yêu cầu từng ca, tự dọn Popen handle. Không khởi động/reset khi import/collection; không đọc chéo DB.
- TV2: LMS/mapper/router đã có test; test_e2e_hub còn khung. TV3: Finance/Notification/logger đã có test; test_idempotency còn khung, fixture/runner chung còn cần sửa.
- test_plan_schedule có 7 ca lịch, không thay TC-01–10. Các finding còn lại ghi riêng trong review TV1.

```powershell
./.venv/Scripts/python.exe -m pytest -q
./.venv/Scripts/python.exe tests/run_p2p_baseline.py --phase baseline
./.venv/Scripts/python.exe tests/run_p2p_baseline.py --phase extension
```

Mỗi lượt tạo evidence mới, kiểm tra case/teardown và hash nguồn. Không có Newman được ghi not_run; pytest bị lỗi/skip/zero case hoặc thiếu proof không được báo đạt. Có thể chỉ định --newman-cli/--node hoặc --baseline-dir; xem [bàn giao](../docs/BAN_GIAO_TV1_20261201.md). Baseline gốc và các gói 139/151 test được giữ làm lịch sử.

E2E00: `demo_cluster` uses isolated temporary databases/ports and records real registration IDs. `python scripts/run_scenarios.py --profile both` runs both baselines; `--profile p2p_4app` includes Notification. See [E2E00](../docs/E2E00.md).
