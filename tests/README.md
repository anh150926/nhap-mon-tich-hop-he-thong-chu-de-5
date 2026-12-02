# Kiểm thử trên bản ghép ngày 02/12/2026

Kết quả và môi trường thực tế: [biên bản ghép](../docs/MERGE_REVIEW_20261202.md). Bằng chứng 139/151/162 test ngày 01/12 giữ làm lịch sử, không thay kết quả suite mới.

- Academic/common/client, LMS/Hub mapper/router/logger, Finance/Notification có unit/API test.
- test_e2e_p2p có sáu ca HTTP baseline; test_e2e_p2p_extension có bốn ca HTTP bốn app và các ca client. test_e2e_hub có sáu ca HTTP baseline, validation/trùng, persistence và thiếu giá.
- test_idempotency có ba ca API trong tiến trình với TestClient, kiểm tra cả event_id và registration_id. Các ca này không phải nhiều process/port.
- test_cluster_lifecycle kiểm tra PID chính xác, giữ metadata khi dừng lỗi, giới hạn reset và không start nếu cổng bận. test_e2e_smoke thực sự start/đăng ký/stop/reset bằng runner; fixture ghi ID phản hồi thật và xác minh cổng đóng, DB đã xóa.
- test_p2p_runner kiểm tra controller với child giả; test_package_submission kiểm tra đóng gói. test_plan_schedule là mô hình lịch. Các nhóm này không thay bằng chứng nghiệp vụ.

```powershell
./.venv/Scripts/python.exe -m pytest -q
./.venv/Scripts/python.exe scripts/run_scenarios.py --profile both
./.venv/Scripts/python.exe scripts/run_scenarios.py --profile p2p_4app
./.venv/Scripts/python.exe scripts/run_dup01.py
```

E2E00 giữ cả demo_cluster, demo_profile và run_demo_cluster để tương thích. Không start/reset khi collection. EXTH/FAILH/CMP01/cài sạch/báo cáo cuối và xác nhận reviewer chưa tự hoàn thành. Không có Newman phải ghi not_run; controller P2P giữ baseline gốc trước EXTP và so hash nguồn mỗi lượt.
