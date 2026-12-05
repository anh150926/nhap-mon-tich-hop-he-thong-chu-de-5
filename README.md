# Bài tập lớn — Nhập môn Tích hợp Hệ thống (RIPT1305)

> **Báo cáo tổng nhóm ngày 05/12/2026:** [bản Word](report/BAO_CAO_TONG_NHOM16_CHUDE05.docx) và [PDF](report/BAO_CAO_TONG_NHOM16_CHUDE05.pdf) đã được biên soạn lại theo slide học phần, có đủ ba thành viên nhóm 16. Đây là báo cáo chung mới; các bản có tên TV1_DRAFT hoặc FINAL_DRAFT là bản nguồn trước đó. [Phân tích slide và bố cục](docs/PHAN_TICH_SLIDE_BAO_CAO_TONG_20261205.md). Trạng thái kế hoạch và bằng chứng từng lượt chạy bên dưới được giữ theo nguồn gốc, không tự xác nhận thay việc review hoặc nộp bài của nhóm.

> Đồng bộ Git 04/12: đã nhận FAILH, ENV01, GUIDE01 và phần REP02, đồng thời chia phần TV1 thành năm commit. Bản ghép đạt **282 test** trong venv mới và pip check đạt. [Chi tiết hợp nhất và kết quả kiểm tra](docs/GIT_SYNC_20261204.md). Các số liệu tiến độ bên dưới giữ theo kế hoạch đã cung cấp; nhận sản phẩm không thay xác nhận review/nghiệm thu của nhóm.

> Sau bàn giao QA01 của TV2: TV1 đã review tài liệu, chỉnh lệnh/diễn giải và kiểm chứng bằng 6 test tập trung cùng 4 smoke profile đạt; xem [biên bản QA01](docs/REVIEW_QA01_TV1_20261204.md). REP03 cũng đã ghép. Kết quả review không thay M05/M06 hoặc lượt tự luyện của từng người.

**Chủ đề 05:** So sánh Point-to-Point và Hub-and-Spoke trong EAI, qua nghiệp vụ đăng ký học phần. Giảng viên chỉ định đề tài; nhóm tự chốt phạm vi và phân công. Báo cáo tổng được nộp qua Google Form theo ảnh thông báo ngày 05/12.

Hạn nộp hiện hành: **20h00 ngày 07/12/2026, giờ Việt Nam (UTC+07:00)**, theo thông tin và ảnh Google Form TV1 cung cấp ngày 05/12. Hạn này thay lịch 08/12 đã ghi trước đó. [Hướng dẫn nộp báo cáo tổng](docs/HUONG_DAN_NOP_BAO_CAO_TONG.md). Các tài liệu kế hoạch ngày 04/12 bên dưới được giữ để đối chiếu lịch sử. [Phân tích chi tiết TV1](docs/TV1_DEN_0812.md), [đầu vào chờ TV2/TV3](docs/BAN_GIAO_CHO_TV2_TV3.md), [hồ sơ kiểm tra](evidence/deep_source_review_20261204/README.md).

Thư mục bàn giao nằm ngay trong dự án: [NOP_BAI](NOP_BAI/). Đọc [DOC_TRUOC_KHI_NOP.md](NOP_BAI/DOC_TRUOC_KHI_NOP.md) để chọn đúng báo cáo tổng Word/PDF và phân biệt các gói nguồn cũ.

Tiến độ theo hồ sơ kế hoạch ngày 04/12 (không phải biên nhận nộp bài):

Rà soát và đồng bộ bổ sung theo yêu cầu TV1: [các điểm đã sửa và phạm vi kiểm tra](docs/RA_SOAT_DONG_BO_TV1_20261204.md). Bản Word và trạng thái phân công được giữ nguyên; các ghi chú tiến độ cũ đã được đối chiếu lại.

| Phạm vi | Trạng thái theo hồ sơ và cập nhật báo cáo |
|---|---|
| Việc TV1 theo kế hoạch ngày 04/12 | Hoàn thành 10/12; PACK01/SUB01 đã chuẩn bị độc lập, chờ đầu vào và nộp thực tế |
| Review chéo của TV1 theo kế hoạch | Đã review kỹ thuật 8/9 sản phẩm, gồm tài liệu QA01; bản báo cáo tổng Word/PDF mới đã được biên soạn và rà soát ngày 05/12. QA01/M05/M06 vẫn cần nghiệm thu phần tự chạy/giải thích của nhóm |
| Toàn kế hoạch | 27/40 dòng Hoàn thành; chưa hoàn thành toàn bộ dự án |
| Cấu hình đã kiểm chứng | P2P 3-app, Hub 3-app, P2P 4-app, Hub 4-app; kèm các ca lỗi đã ghi nhận |
| Phần nhóm tiếp tục | Đọc lại báo cáo tổng mới, tự chạy và luyện giải thích sản phẩm; đại diện nhóm nộp và lưu biên nhận thực tế |

Rà soát 04/12: **280 test và bảy ca HTTP đạt**, source hash khớp và các cổng kiểm thử đã đóng; [kết quả](evidence/deep_source_review_20261204/verification/run.json). Suite và bảy ca HTTP có log riêng trong cùng lượt xác minh. Kiểm tra bổ sung toàn bộ fixture trên bốn cấu hình đạt 20 đăng ký hợp lệ, 24 đầu vào lỗi và 4 yêu cầu trùng; không cộng chúng vào số test pytest. Xem [phát hiện và sửa lỗi](docs/RA_SOAT_SAU_TOAN_BO_20261204.md). Kiểm tra gói giải nén/venv mới được lưu trong thư mục bàn giao ngoài source. Newman 50/50 thuộc lượt ghép 02/12; các kết quả cũ giữ nguyên trong [hồ sơ bằng chứng](evidence/README.md).

## 1. Phạm vi và nguyên tắc

Nhóm dùng Python, FastAPI, HTTP/JSON đồng bộ, SQLite riêng từng ứng dụng, pytest và Postman. requirements.txt đã khóa phiên bản theo ENV01; từng phiên bản Python đã chạy được ghi riêng trong bằng chứng ENV01, GUIDE01 và lượt tích hợp mới.

1. Academic nhận `student_id`, `course_code`, `semester`, kiểm tra dữ liệu, sinh `registration_id`/`event_id` và lưu yêu cầu.
2. P2P: Academic ánh xạ và gọi LMS/Finance trực tiếp; bật Notification thì gọi thêm dịch vụ thông báo giả lập.
3. Hub: Academic gửi sự kiện chuẩn đến Hub; Hub ánh xạ, định tuyến và ghi log. Hub gửi LMS/Finance ở baseline; khi ENABLE_NOTIFICATION=1, Hub thêm mapping, route và kiểm tra ACK Notification.
4. Finance tự tra đơn giá và tính `amount = credits × unit_price`; Academic/Hub không sở hữu công thức học phí.
5. Một đích lỗi không ngăn thử các đích khác; kết quả là `SUCCESS`, `PARTIAL` hoặc `FAILED`. Không tự retry POST, replay hay rollback liên ứng dụng.
6. Notification chỉ ghi nhận gửi giả lập `SIMULATED`, không gửi email/SMS thật.

Contract hiện hành: [API_CONTRACT.md](docs/API_CONTRACT.md). Payload minh họa ở [data/examples](data/examples/README.md); số liệu thực nghiệm ở [evidence](evidence/README.md).

## 2. Thành phần và phân công

| Thành phần | Cổng | DB riêng | Chủ trì |
|---|---|---|---|
| Academic, P2P/Hub client | 8001 | academic.db | TV1 |
| LMS | 8002 | lms.db | TV2 |
| Finance | 8003 | finance.db | TV3 |
| Notification mock | 8004 | notification.db | TV3 |
| Hub API/router/mapper | 8000 | Ghi qua logger | TV2 |
| Hub logger | Dùng trong Hub | hub_logs.db | TV3 |
| Config/HTTP client/log chung | — | — | TV1 |
| Runner/reset/fixture | — | Runtime riêng từng lượt | TV3 |

Cấu hình dùng `ARCH=P2P|HUB` và `ENABLE_NOTIFICATION=0|1`. `common/Set-DemoProfile.ps1` nạp biến môi trường cho từng terminal; runner tự cấu hình cụm/cổng/runtime riêng. `.env` không tự được nạp. Xem [ghép nối](docs/HUONG_DAN_GHEP_NOI.md).

## 3. Kế hoạch và tài liệu

- [Excel](plan/IMPLEMENTATION_PLAN.xlsx), [CSV](plan/IMPLEMENTATION_PLAN.csv), [Markdown](plan/IMPLEMENTATION_PLAN.md): cùng 40 nhiệm vụ, người chủ trì/review, ưu tiên, ngày mục tiêu/thực tế, phụ thuộc, sản phẩm và bằng chứng; không theo dõi giờ làm.
- [Phụ thuộc và tiến độ](plan/SCHEDULE_ANALYSIS.md): tổng hợp từ CSV bằng `python scripts/analyze_plan.py`; không sửa trạng thái kế hoạch.
- [Phân công](docs/PHAN_CONG_CONG_BANG.md), [điều phối](docs/DIEU_PHOI_CONG_VIEC.md), [ma trận test](docs/TEST_MATRIX.md), [checklist đến 03/12](docs/NGHIEM_THU_DEN_0312.md).
- [Bản đồ dự án](docs/CAU_TRUC_DU_AN.md), [hướng dẫn theo thành viên](docs/HUONG_DAN_BAT_DAU.md), [báo cáo tổng nhóm 16](report/BAO_CAO_TONG_NHOM16_CHUDE05.pdf).

P0/P1 là việc cơ sở; P2/OPT01 là tùy chọn. Mỗi người tự phối hợp cách làm để hoàn thành nhiệm vụ và bàn giao đúng hạn. Giữ ngày mục tiêu để đối chiếu, chỉ điền ngày thực tế theo việc đã xảy ra. Hạn nộp hiện hành là **20h00 ngày 07/12/2026** qua Google Form. Xem [hướng dẫn nộp](docs/HUONG_DAN_NOP_BAO_CAO_TONG.md); lịch mục tiêu cũ trong kế hoạch chỉ dùng đối chiếu.

M01/M02/M03 đã chốt kỹ thuật. M04 đã đủ đầu vào mở rộng/đối soát, còn cần checklist chốt mốc. M05 còn chờ phần nhóm; một máy/venv mới không thay cho ba thành viên tự chạy. Hub 4-app đã được kiểm chứng riêng.

## 4. GUIDE01 — cài đặt và chạy demo trên Windows

Hướng dẫn này dành cho PowerShell, Python 3.12 và chạy từ thư mục gốc của repo. Runner tạo cụm dịch vụ cùng cấu hình cổng và cơ sở dữ liệu riêng cho từng profile. `.env` không tự nạp; khi chạy thủ công bằng các terminal Uvicorn, phải nạp `common/Set-DemoProfile.ps1` trong từng terminal dịch vụ.

Nếu đường dẫn repo có dấu tiếng Việt, đặt encoding UTF-8 trong PowerShell trước khi chạy các lệnh Python để các lệnh in đường dẫn (đặc biệt reset xem trước) không lỗi encoding:

```powershell
$env:PYTHONIOENCODING = 'utf-8'
```

### 4.1. Cài môi trường

Kiểm tra Python trước:

```powershell
python --version
```

Kết quả cần là Python 3.12.x. Tạo môi trường ảo và cài đúng dependencies trong repo:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
```

`pip check` thành công khi báo `No broken requirements found.` Các lệnh sau dùng trực tiếp Python trong `.venv`, không cần kích hoạt môi trường. Nếu `python` không trỏ tới Python 3.12, cài Python 3.12 rồi gọi đúng executable của bản đó để tạo `.venv`.

### 4.2. Bốn cấu hình demo

| Profile | Kiến trúc | Dịch vụ | Cổng mặc định |
|---|---|---|---|
| `p2p_3app` | P2P | Academic, LMS, Finance | 8001–8003 |
| `hub_3app` | Hub | Hub, Academic, LMS, Finance | 8000–8003 |
| `p2p_4app` | P2P | Academic, LMS, Finance, Notification mock | 8001–8004 |
| `hub_4app` | Hub | Hub, Academic, LMS, Finance, Notification mock | 8000–8004 |

Notification chỉ ghi nhận `SIMULATED`, không gửi email/SMS. Lệnh `--profile both` bên dưới chỉ chạy `p2p_3app` và `hub_3app`, không bao gồm hai cấu hình 4-app.

### 4.3. Chạy smoke trên cả bốn cấu hình

Mỗi lệnh chạy test với dịch vụ thật, dữ liệu và cổng cô lập; script tự dọn cụm sau lượt chạy và lưu log/bằng chứng dưới `evidence/e2e00_smoke_<thời-điểm>/<profile>/`.

```powershell
.\.venv\Scripts\python.exe scripts/run_scenarios.py --profile p2p_3app
.\.venv\Scripts\python.exe scripts/run_scenarios.py --profile hub_3app
.\.venv\Scripts\python.exe scripts/run_scenarios.py --profile p2p_4app
.\.venv\Scripts\python.exe scripts/run_scenarios.py --profile hub_4app
```

Mỗi profile đạt khi pytest kết thúc với `1 passed`. Chỉ ghi nhận profile/lệnh có kết quả thực tế; không xem `both` là bằng chứng cho 4-app.

### 4.4. Chạy bộ kiểm thử và ca lỗi

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe scripts/run_dup01.py
.\.venv\Scripts\python.exe -m pytest -q tests/test_e2e_hub_failh.py
```

Dòng đầu chạy suite hiện có. `run_dup01.py` kiểm tra nhận lặp và xung đột ở LMS, Finance, Notification qua TestClient trong tiến trình, không phải request qua mạng. `test_e2e_hub_failh.py` chạy cụm Hub 4-app thật: TC-05 dừng Hub phải cho Academic trả `503/FAILED`, không phát sinh bản ghi mới ở đích; TC-07 dừng Finance phải cho kết quả `200/PARTIAL`, LMS và Notification thành công, Finance lỗi và Hub ghi log ba đích. Hai ca kiểm tra riêng việc bật lại dịch vụ không tự gửi bù hoặc rollback. Đây là hành vi kỳ vọng từ code/test; chỉ báo đã đạt khi lệnh chạy thành công.

### 4.5. Chạy thủ công, gửi đăng ký và đọc kết quả

Khởi động một profile (ví dụ Hub 4-app), xem trạng thái health và gửi dữ liệu mẫu:

```powershell
.\.venv\Scripts\python.exe scripts/run_cluster.py start --profile hub_4app
.\.venv\Scripts\python.exe scripts/run_cluster.py status --profile hub_4app
$registration = Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8001/registrations -ContentType 'application/json' -Body '{"student_id":"SV001","course_code":"THHT01","semester":"2026-1"}'
$registration | ConvertTo-Json -Depth 8
```

Health cần là `true` cho Hub, Academic, LMS, Finance và Notification. Đăng ký hợp lệ, mọi đích thành công: HTTP `201`, `integration_status=SUCCESS`. Lưu hai ID từ response rồi dùng chúng để đối soát cùng một yêu cầu giữa các ứng dụng:

```powershell
$eventId = $registration.event_id
$registrationId = $registration.registration_id
$filter = "event_id=$eventId"
Invoke-RestMethod "http://127.0.0.1:8001/registrations?$filter" | ConvertTo-Json -Depth 8
Invoke-RestMethod "http://127.0.0.1:8002/enrollments?$filter" | ConvertTo-Json -Depth 8
Invoke-RestMethod "http://127.0.0.1:8003/invoices?$filter" | ConvertTo-Json -Depth 8
Invoke-RestMethod "http://127.0.0.1:8004/notifications?$filter" | ConvertTo-Json -Depth 8
Invoke-RestMethod "http://127.0.0.1:8000/logs?$filter" | ConvertTo-Json -Depth 8
```

Đối chiếu cả `event_id` và `registration_id` trong Academic, LMS, Finance và Notification. Hub log chỉ lưu `event_id`, `target`, `status` cùng thông tin phản hồi/thời gian; lọc log theo `event_id` rồi xác nhận các đích và trạng thái, không đòi `registration_id` ở log. Hub/P2P 3-app không có Notification nên bỏ truy vấn cổng 8004; P2P không có Hub nên không truy vấn cổng 8000. Đổi `--profile` và cổng truy vấn tương ứng nếu dùng cấu hình khác. Khi tất cả đích hoạt động, dự kiến Academic là `201/SUCCESS`; lỗi một phần có đích thành công và đích lỗi thì `200/PARTIAL`; Hub không truy cập được thì `503/FAILED`; lặp lại khóa SV/môn/kỳ thì `409 REGISTRATION_EXISTS`. Response HTTP và `integration_status` đều cần đọc.

### 4.6. Dừng cụm, reset dữ liệu và xử lý cổng bận

Dừng profile sau khi chạy thủ công; kiểm tra trạng thái trước khi reset. Reset mặc định chỉ xem trước, thêm `--yes` mới xóa DB demo của profile đã chọn:

```powershell
.\.venv\Scripts\python.exe scripts/run_cluster.py stop --profile hub_4app
.\.venv\Scripts\python.exe scripts/run_cluster.py status --profile hub_4app
.\.venv\Scripts\python.exe scripts/reset_demo.py --profile hub_4app
.\.venv\Scripts\python.exe scripts/reset_demo.py --profile hub_4app --yes
```

Reset chỉ chạy sau khi cụm đã dừng và sẽ xóa dữ liệu demo của profile đó. Không reset thư mục `evidence/`. Runner `stop` dừng toàn bộ cụm do runner quản lý; nó không có tùy chọn dừng riêng Hub/Finance. Dùng bài test FAILH để kiểm tra việc dừng một dịch vụ riêng.

Nếu báo `Port <n> is busy; no processes started.`, thử dải cổng khác, ví dụ:

```powershell
.\.venv\Scripts\python.exe scripts/run_cluster.py start --profile hub_4app --base-port 8100
.\.venv\Scripts\python.exe scripts/run_cluster.py status --profile hub_4app --base-port 8100
.\.venv\Scripts\python.exe scripts/run_cluster.py stop --profile hub_4app --base-port 8100
```

Runner kiểm tra các cổng trước khi khởi động. Dùng cùng `--base-port` cho `status`/`stop`; nếu có runner record cũ, dừng đúng profile/runtime trước khi chạy lại. Không dừng tiến trình khác chỉ vì nó đang dùng cổng.

### 4.7. Chạy thủ công từng dịch vụ (khi cần)

Mở một PowerShell terminal cho mỗi dịch vụ. Trong từng terminal, nạp cùng profile và base port trước khi chạy lệnh Uvicorn tương ứng. Ví dụ Hub 4-app, cổng mặc định:

```powershell
. .\common\Set-DemoProfile.ps1 -Profile hub_4app
.\.venv\Scripts\python.exe -m uvicorn hub.app:app --host 127.0.0.1 --port 8000
```

Các terminal còn lại cũng dot-source script này, rồi chạy `services.academic.app:app` ở 8001, `services.lms.app:app` ở 8002, `services.finance.app:create_app --factory` ở 8003 và `services.notification.app:app` ở 8004. Dừng từng terminal bằng `Ctrl+C`. Không dùng cách này đồng thời với runner trên cùng dải cổng/runtime.

## 5. Kiểm thử, bằng chứng và đóng gói

Test service/client và E2E nhánh nào do chủ trì nhánh đó cung cấp; TV3 duy trì fixture chung. Kết quả và bằng chứng theo [ma trận test](docs/TEST_MATRIX.md). Các bộ chạy có ngày khác nhau giữ nguyên số test, hash, request/response và snapshot của chính lượt đó.

Postman phải chọn đúng folder và profile sạch; xem [hướng dẫn Postman](postman/README.md). Không chạy toàn collection để thay các bước start/stop giữa ca baseline, mở rộng và lỗi.

```powershell
python scripts/check_structure.py
python scripts/analyze_plan.py --as-of 2026-12-04
```

Hai lệnh này kiểm tra cấu trúc/cú pháp và tổng hợp kế hoạch, không thay kiểm thử nghiệp vụ. [Công cụ đóng gói](docs/CHUAN_BI_DONG_GOI_TV1.md) mới là chuẩn bị PACK01; bản cuối vẫn chờ FINAL01/M05 và bước chạy bản giải nén.

### 5.1. Kiểm thử, bằng chứng và checklist GUIDE01

- [x] Python 3.12.6; tạo môi trường sạch, cài dependencies và `pip check` thành công. [Cài sạch](evidence/GUIDE01_validation_20261204_1918/clean-install.txt), [kiểm tra môi trường](evidence/GUIDE01_validation_20261204_1918/environment.txt).
- [x] Smoke riêng cho cả bốn profile đều đạt `1 passed`: [p2p_3app](evidence/e2e00_smoke_20261204_1918/p2p_3app/pytest.txt), [hub_3app](evidence/e2e00_smoke_20261204_1918/hub_3app/pytest.txt), [p2p_4app](evidence/e2e00_smoke_20261204_1918/p2p_4app/pytest.txt), [hub_4app](evidence/e2e00_smoke_20261204_1918/hub_4app/pytest.txt).
- [x] Suite đầy đủ: `237 passed` (một cảnh báo deprecation của Starlette/httpx); DUP01 đạt cho LMS, Finance, Notification; FAILH `2 passed`. [Pytest](evidence/GUIDE01_validation_20261204_1918/pytest-full.txt), [JUnit](evidence/GUIDE01_validation_20261204_1918/pytest-junit.xml), [DUP01](evidence/dup01_runs/guide01_20261204_1918/run.json), [FAILH](evidence/GUIDE01_validation_20261204_1918/failh.txt).
- [x] Demo Hub 4-app: gửi đăng ký thành công; hai ID khớp trong Academic, LMS, Finance, Notification. Hub log được đối chiếu theo `event_id` với ba đích thành công. [Bằng chứng API](evidence/GUIDE01_validation_20261204_1918/manual-demo.json).
- [x] Health, dừng cụm, status sau dừng, reset xem trước và xác nhận reset dữ liệu demo đều đạt. [Reset](evidence/GUIDE01_validation_20261204_1918/manual-reset-recovery.txt).
- [x] Dải cổng thay thế `8100–8104` chạy start/status/stop thành công. Không gặp cổng bận trong lượt kiểm chứng nên chưa cố ý chiếm cổng để tạo lỗi. [Kết quả](evidence/GUIDE01_validation_20261204_1918/port-override.txt).

Liên kết hướng dẫn Postman: [Postman README](postman/README.md); contract API: [API_CONTRACT.md](docs/API_CONTRACT.md); profile và biến môi trường: [Set-DemoProfile.ps1](common/Set-DemoProfile.ps1); runner: [run_cluster.py](scripts/run_cluster.py), [run_scenarios.py](scripts/run_scenarios.py), [reset_demo.py](scripts/reset_demo.py); test lỗi Hub: [test_e2e_hub_failh.py](tests/test_e2e_hub_failh.py). Kết quả này là kiểm chứng một máy trên Windows, không phải cross-check trên ba máy/người.

## 6. Làm việc nhóm và lịch sử

Mỗi tệp có người phụ trách; đổi API phải cập nhật contract, client, mapper và test liên quan. Phần TV2/TV3 chưa triển khai giữ theo nhiệm vụ hiện tại. [GitFlow](docs/GITFLOW_TV1.md) hướng dẫn tự rà soát và commit; không cần tạo lại các nhánh đã merge.

Bản ghép 02/12 ở `78716ca`; hồ sơ M03 đã được người dùng commit local tại `6c90967`. Các chỉnh sửa TV1 ngày 04/12 đã được chia commit và ghép theo [biên bản đồng bộ Git](docs/GIT_SYNC_20261204.md). Hồ sơ có ngày 01/12 và [biên bản merge 02/12](docs/MERGE_REVIEW_20261202.md) là lịch sử, không thay trạng thái hiện hành trong kế hoạch và quyết định chốt.
