# ENV01 — Xác minh môi trường cài đặt tái lập

- **Chủ trì:** TV2 (`chore/tv2-env01-reproducible-env`)
- **Hệ điều hành kiểm chứng:** Windows 11 (PowerShell)
- **Phiên bản Python kiểm chứng:** Python 3.15.0
- **Kết quả `pip check`:** `No broken requirements found.`
- **Kết quả `pytest -q` trên `.venv` sạch:** `250 passed, 1 warning in 105.12s`

## Bộ lệnh cài đặt chuẩn trên Windows (PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
$env:PYTHONUTF8 = "1"
$env:PYTHONIOENCODING = "utf-8"
python -m pip install --upgrade pip
pip install -r requirements.txt
pip check
python -m pytest -q
```

## Lưu ý bàn giao cho GUIDE01 (README)
- `requirements.txt` đã khóa cứng đủ 26 gói (6 thư viện chính và 20 thư viện phụ thuộc) để cài lại đồng nhất giữa các máy.
- Trên Windows PowerShell, cần bật `$env:PYTHONUTF8 = "1"` và `$env:PYTHONIOENCODING = "utf-8"` để tránh lỗi mã hóa tiếng Việt khi ghi log và chạy kịch bản kiểm thử.
- Nếu gặp cảnh báo `StarletteDeprecationWarning` từ `fastapi.testclient`, đây là cảnh báo tương thích nội bộ của FastAPI và không ảnh hưởng kết quả chạy.

## Bằng chứng đính kèm
- `python_version.txt`: phiên bản Python trong `.venv` mới.
- `pip_install.txt`: nhật ký cài đặt từ `requirements.txt`.
- `pip_check.txt`: kết quả kiểm tra xung đột gói.
- `pip_freeze.txt`: danh sách gói thực tế sau khi cài sạch.
- `pytest_clean_venv.txt`: kết quả chạy toàn bộ 250 test trên `.venv` sạch.