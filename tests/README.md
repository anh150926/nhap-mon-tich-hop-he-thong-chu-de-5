# tests

**Chủ trì:** TV1/TV2/TV3 theo từng tệp. **Mã việc:** E2E00, E2EP, E2EH, DUP01.

`test_plan_schedule.py` có 7 ca mô hình lịch. TV1 có test_academic.py, test_common.py, test_p2p_client.py, test_hub_client.py và test_academic_http.py; TV2 có test_lms.py/test_transformers.py. TV3 có test_finance.py, test_notification.py và tests/test_idempotency.py cho DUP01. `test_hub_logger.py` và một số E2E chung vẫn có phạm vi riêng; suite xanh không nghiệm thu những ca chưa chạy. `conftest.py` và fixture chung vẫn do TV3 phụ trách.

`test_academic_http.py` chạy HTTP localhost thật với DB/cổng tạm, Finance không có dịch vụ; hai nhánh phải PARTIAL và trùng phải 409. Đây chưa phải baseline E2EP/E2EH có đủ ba ứng dụng. Chạy `python -m pytest -q`; bằng chứng ở evidence/academic_core_20261201/.

Dùng tmp_path/DB/cổng riêng khi triển khai. Cấu hình test cùng profile và chính sách timeout; không dùng stub thay bằng chứng E2E. Ca tương ứng và nơi lưu evidence xem docs/TEST_MATRIX.md.

Các tệp khung không chứng minh đầu việc đã hoàn thành. Contract chính nằm ở [API_CONTRACT.md](../docs/API_CONTRACT.md).

`test_handoff_contract.py` kiểm tra mẫu bàn giao qua model thật, so adapter P2P với mapper Hub và kiểm tra envelope mẫu với client Academic. Đây là kiểm tra contract có transport giả, không thay E2E có Finance thật. Các finding chưa sửa của Hub/LMS ghi riêng ở evidence/integration_review_20261201/member_findings.json; audit probe không phải test đã pass.

E2E00 now provides a lazy `demo_cluster` fixture and `test_e2e_smoke.py`. Run `python scripts/run_scenarios.py --profile both` for one real registration through each 3-app baseline; evidence is written under `evidence/e2e00_smoke_<timestamp>/`. Detailed branch assertions in `test_e2e_p2p.py` and `test_e2e_hub.py` remain owned by TV1 and TV2.
