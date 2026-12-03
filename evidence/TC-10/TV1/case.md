# TC-10/TV1 — kiểm tra cài sạch một môi trường

**Ngày thực hiện:** 02/12/2026, làm sớm cho mục tiêu M05 ngày 06/12. **Trạng thái:** Đã chốt kỹ thuật phần TV1 cho các cấu hình hiện có trên một máy theo ủy quyền; không cần ký xác nhận. M05 chung còn thiếu Hub4/EXTH và đối soát tương ứng, không nhận đã chạy ba máy.

## Môi trường và phương pháp

- Source base local: 6c90967, backend đã merge ở 78716ca; thêm tool TV1 mới được lưu hash trong [run.json](../../tv1_until_0612_20261202/clean_run/run.json).
- Tạo venv mới hoàn toàn, cài requirements.txt từ đầu; pip install exit 0, pip check exit 0. [Thiết lập](../../tv1_until_0612_20261202/clean_install/setup.json), [log cài](../../tv1_until_0612_20261202/clean_install/pip_install.txt), [bộ phiên bản thực tế](../../tv1_until_0612_20261202/clean_install/requirements_resolved.txt).
- Python 3.12.6/Windows; một máy. Agent chạy theo yêu cầu TV1; không nhận là TV2/TV3 đã tự chạy hoặc có ba máy độc lập.
- Log pip ban đầu có cảnh báo encoding khi in đường dẫn có dấu; package cài thành công và pip check đạt. Lệnh tái lập bên dưới bật UTF-8 để tránh cảnh báo đó.

## Kết quả

- 180 test trong venv mới đạt, không failure/error/skip; [JUnit](../../tv1_until_0612_20261202/clean_run/full_suite.xml).
- P2P3, Hub3, P2P4: 201/SUCCESS, ID/dữ liệu ghi danh/hóa đơn/thông báo đúng.
- P2P4 khi Finance dừng: 200/PARTIAL; LMS/Notification thành công; sau khôi phục Finance vẫn chưa có hóa đơn, đăng ký lại trả 409 và không tự gửi bù.
- Hub3 khi Hub dừng: 503/FAILED; các app đích vẫn health nhưng không nhận dữ liệu mới. Hub3 khi LMS dừng vẫn gửi Finance và tạo hóa đơn đúng.
- Sáu ca HTTP đều dọn tiến trình; nguồn không thay đổi khi chạy. [Ca, response, snapshot, log](../../tv1_until_0612_20261202/clean_run/http_cases/).
- Chưa có Hub4 do EXTH chưa bàn giao; GUIDE01/ENV01/FAILH và ba checklist thành viên vẫn cần nghiệm thu riêng. Không tự chốt toàn bộ M05.

## Chạy lại trên máy TV1

Trong bản source riêng, tạo venv mới (không xóa/ghi đè venv đang dùng), sau đó:

```powershell
$env:PYTHONUTF8 = '1'
$env:PYTHONIOENCODING = 'utf-8'
python -m venv .venv-tv1-clean
./.venv-tv1-clean/Scripts/python.exe -m pip install -r requirements.txt
./.venv-tv1-clean/Scripts/python.exe -m pip check
./.venv-tv1-clean/Scripts/python.exe tools/verify_tv1_delivery.py --output evidence/tv1_manual_clean_run
```

Output phải là thư mục mới/rỗng; tool không ghi đè evidence cũ hoặc reset profile demo đang dùng. Ghi người chạy/ngày/máy thực tế khi TV1 tự tái lập; không sao chép chữ ký hoặc môi trường của lượt agent.


## Kiểm tra lại sau EXTH

Ngày 03/12, bản ZIP mới giải nén và cài venv mới đạt 235 test/bảy ca HTTP, gồm Hub4. Đây vẫn là một môi trường của TV1, chưa xác nhận ba thành viên tự chạy hoặc chốt M05. [Kết quả](../../deep_sync_20261203/unpacked/verification.json).
