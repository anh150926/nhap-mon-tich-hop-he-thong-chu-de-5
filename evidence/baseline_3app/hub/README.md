# Baseline Hub-and-Spoke (3 ứng dụng)

**Chủ trì:** TV2 (`E2EH`)  
**Trạng thái:** Đã chạy nghiệm thu cụm thật và đóng băng baseline 3 ứng dụng trước khi triển khai mở rộng `EXTH`.

## Thông tin phiên bản và môi trường chạy
- **Phiên bản nguồn (commit):** `<COMMIT_HASH>` (nhánh `develop`)
- **Thời gian chạy:** `2026-12-02`
- **Cấu hình:** `ARCH=HUB`, `ENABLE_NOTIFICATION=0`, `DEMO_PROFILE=hub_3app`, `HUB_TIMEOUT_SECONDS=8`, `HUB_TARGET_TIMEOUT=2`
- **Môi trường & thư viện:** Windows (`win32`), Python `3.15.0`, `pytest 9.2.0`, `anyio 4.16.0`, `fastapi`, `uvicorn`, `httpx`, SQLite độc lập theo dịch vụ (`academic.db`, `lms.db`, `finance.db`, `hub_logs.db`).

## Lệnh tái lập
```powershell
$env:TV2_EVIDENCE_DIR = "evidence/baseline_3app/hub"
./.venv/Scripts/python.exe -m pytest tests/test_e2e_hub.py -v
Remove-Item Env:\TV2_EVIDENCE_DIR