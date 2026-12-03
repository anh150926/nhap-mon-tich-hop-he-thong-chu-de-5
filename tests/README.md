# Kiểm thử trên bản ghép ngày 02/12/2026

> Rà soát sâu sau EXTH ngày 03/12: bản ZIP giải nén trong venv mới đạt **235 test và bảy ca HTTP**, gồm Hub4; đối chiếu độc lập JUnit, dữ liệu, cleanup, cổng và hash nguồn. [Kết quả](../evidence/deep_sync_20261203/unpacked/verification.json). Các lượt cũ bên dưới giữ đúng số liệu lịch sử; chưa chốt PACK01/SUB01 hoặc nghiệm thu toàn nhóm.

> Rà soát TV1 mới nhất: **228 test và sáu ca HTTP đạt từ ZIP trong venv mới**, có đối chiếu độc lập JUnit/HTTP/cleanup/hash. [Chi tiết](../evidence/tv1_reaudit_20261203/review.json). Các số 209/193 dưới đây thuộc lượt lịch sử; chưa nghiệm thu gói cuối hoặc nộp bài.

> Lượt kiểm chứng PACK01/TV1 đến 08/12: 209 test và sáu ca HTTP từ bản ZIP trong venv mới đạt. Hai mươi test cho package_submission/verify_package kiểm tra tính toàn vẹn, điều kiện gói cuối và các nhánh lỗi; [kết quả](../evidence/tv1_until_0812_20261203/unpacked/verification.json). Các số 193/180 bên dưới là lượt lịch sử.

Lượt mới: 193 test đạt, gồm `test_tv1_delivery.py` với 13 regression kiểm tra thiếu ca, lỗi setup/startup/HTTP, timeout, phân loại HTTP-only và chờ đóng cổng. [Biên bản](../docs/RA_SOAT_BO_SUNG_TV1_20261202.md). Fixture giả chỉ dùng unit test; sáu ca HTTP thật lưu riêng.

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

E2E00 giữ cả demo_cluster, demo_profile và run_demo_cluster để tương thích. Không start/reset khi collection. EXTH đã được ghép và TV1 review kỹ thuật sau PR #22. FAILH/CMP01/cài sạch/báo cáo cuối vẫn theo dõi riêng. Không có Newman phải ghi not_run; controller P2P giữ baseline gốc trước EXTP và so hash nguồn mỗi lượt.
