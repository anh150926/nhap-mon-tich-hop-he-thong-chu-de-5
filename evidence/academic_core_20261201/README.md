# Kiểm tra bàn giao Academic — 01/12/2026

- `pytest.txt`: stdout thật của lần chạy toàn bộ suite, 90 passed, 1 cảnh báo deprecation thư viện.
- `pytest.xml`: JUnit của cùng lần chạy, không có test thất bại hoặc skip.
- `versions.json`: Python và dependencies đã dùng; không thay pin phiên bản ENV01.

Lệnh từ thư mục dự án:

```powershell
./.venv/Scripts/python.exe -m pytest -q --junitxml=evidence/academic_core_20261201/pytest.xml
```

Ba ca trong test_academic_http.py dùng HTTP localhost thật và port/DB tạm riêng. Hai ca chạy Academic/LMS/Hub thật với Finance không có dịch vụ → PARTIAL; ca thứ ba chỉ chạy Academic khi Hub không có dịch vụ → 503/FAILED và giữ đăng ký. Chúng không xác nhận baseline đủ ba app, lỗi bốn app hay logger bền vững. Các test client khác dùng dependency/mock hoặc tiến trình mới có ghi trong tên/tài liệu.

Đầu việc chờ reviewer và bàn giao liên quan xem [bàn giao TV1](../../docs/BAN_GIAO_TV1_20261201.md). Không đánh dấu các file test TODO hoặc TC-01–10 đã đạt dựa vào transcript này.

Đã có thêm test mẫu bàn giao, parity mapping và siết validation response của TV1. Các finding chưa sửa trong Hub/LMS được tái hiện riêng tại [integration_review_20261201](../integration_review_20261201/), không bị coi là đã pass theo kết quả 90 test của suite hiện tại.
