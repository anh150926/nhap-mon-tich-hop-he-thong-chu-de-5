# Kiểm tra bản ghép Git ngày 04/12/2026

282 test đạt, 0 failed/error/skipped trong venv mới từ requirements đã khóa; có một cảnh báo deprecation Starlette/httpx. Hai ca FAILH chạy Hub4 thật nằm trong suite. Không cộng 280 test của lượt TV1 trước ghép vào số này.

- [run.json](run.json): Python/môi trường, số test, danh sách commit và hash source chuẩn hóa LF.
- [full_suite.xml](full_suite.xml), [pytest.txt](pytest.txt): kết quả suite đầy đủ.
- [pip_install.txt](pip_install.txt), [pip_check.txt](pip_check.txt), [pip_freeze.txt](pip_freeze.txt): cài sạch và kiểm dependency.
- [structure.txt](structure.txt): 214 tệp cấu trúc/cú pháp đã kiểm.

Toàn bộ đầu nhánh remote có trước lượt này đều là tổ tiên bản ghép. Không có lượt HTTP riêng ngoài các ca của suite được nhận thêm. Hồ sơ ENV01/GUIDE01 trước đó giữ nguyên môi trường và số liệu từng lượt; xem [biên bản hợp nhất](../../docs/GIT_SYNC_20261204.md).
