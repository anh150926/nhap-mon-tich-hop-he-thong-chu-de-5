# tests

**Chủ trì:** TV1/TV2/TV3 theo từng tệp. **Mã việc:** E2E00, E2EP, E2EH, DUP01.

`test_plan_schedule.py` đã có 7 ca cho mô hình lịch, không phải backend/E2E demo. Các tệp test nghiệp vụ mới chỉ có TODO, không có test pass giả hoặc skip che phần chưa làm. TV1/TV2/TV3 tự bổ sung assertion cho phần mình. `conftest.py` do TV3 ghép.

Dùng tmp_path/DB/cổng riêng khi triển khai. Cấu hình test cùng profile và chính sách timeout; không dùng stub thay bằng chứng E2E. Ca tương ứng và nơi lưu evidence xem docs/TEST_MATRIX.md.

Các tệp khung không chứng minh đầu việc đã hoàn thành. Contract chính nằm ở [API_CONTRACT.md](../docs/API_CONTRACT.md).
