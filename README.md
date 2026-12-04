# Bài tập lớn — Nhập môn Tích hợp Hệ thống (RIPT1305)

**Chủ đề 05:** So sánh Point-to-Point và Hub-and-Spoke trong EAI, qua nghiệp vụ đăng ký học phần. Giảng viên chỉ định đề tài; nhóm tự chốt phạm vi và phân công, không có bước đăng ký Form.

Trạng thái đồng bộ ngày **04/12/2026**. Hạn hoàn thiện **08/12/2026** theo thông báo TV1; TV1 tự nộp. [Phân tích chi tiết TV1](docs/TV1_DEN_0812.md), [đầu vào chờ TV2/TV3](docs/BAN_GIAO_CHO_TV2_TV3.md), [hồ sơ kiểm tra](evidence/deep_source_review_20261204/README.md).

Thư mục bàn giao nằm ngay trong dự án: [NOP_BAI](NOP_BAI/). Đọc [DOC_TRUOC_KHI_NOP.md](NOP_BAI/DOC_TRUOC_KHI_NOP.md) để phân biệt phần đã sẵn và gói cuối còn chờ.

Trạng thái hiện tại:

Rà soát và đồng bộ bổ sung theo yêu cầu TV1: [các điểm đã sửa và phạm vi kiểm tra](docs/RA_SOAT_DONG_BO_TV1_20261204.md). Bản Word và trạng thái phân công được giữ nguyên; các ghi chú tiến độ cũ đã được đối chiếu lại.

| Phạm vi | Trạng thái hiện tại |
|---|---|
| Việc TV1 chủ trì đến 08/12 | Hoàn thành 10/12; PACK01/SUB01 đã chuẩn bị độc lập, chờ đầu vào và nộp thực tế |
| Review chéo của TV1 đến 08/12 | Đã làm 7/9; FINAL01/QA01 còn chờ sản phẩm tương ứng |
| Toàn kế hoạch | 27/40 dòng Hoàn thành; chưa hoàn thành toàn bộ dự án |
| Cấu hình đã kiểm chứng | P2P 3-app, Hub 3-app, P2P 4-app, Hub 4-app; kèm các ca lỗi đã ghi nhận |
| Phần để TV2/TV3 tiếp tục | FAILH, ENV01/GUIDE01, nội dung báo cáo và các mốc chung còn thiếu |

Rà soát 04/12: **280 test và bảy ca HTTP đạt**, source hash khớp và các cổng kiểm thử đã đóng; [kết quả](evidence/deep_source_review_20261204/verification/run.json). Suite và bảy ca HTTP có log riêng trong cùng lượt xác minh. Kiểm tra bổ sung toàn bộ fixture trên bốn cấu hình đạt 20 đăng ký hợp lệ, 24 đầu vào lỗi và 4 yêu cầu trùng; không cộng chúng vào số test pytest. Xem [phát hiện và sửa lỗi](docs/RA_SOAT_SAU_TOAN_BO_20261204.md). Kiểm tra gói giải nén/venv mới được lưu trong thư mục bàn giao ngoài source. Newman 50/50 thuộc lượt ghép 02/12; các kết quả cũ giữ nguyên trong [hồ sơ bằng chứng](evidence/README.md).

## 1. Phạm vi và nguyên tắc

Nhóm dùng Python 3.12, FastAPI, HTTP/JSON đồng bộ, SQLite riêng từng ứng dụng, pytest và Postman. Các phiên bản đã chạy được ghi trong bằng chứng; ENV01 chốt môi trường bàn giao cuối vẫn thuộc TV2.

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
- [Bản đồ dự án](docs/CAU_TRUC_DU_AN.md), [hướng dẫn theo thành viên](docs/HUONG_DAN_BAT_DAU.md), [báo cáo tổng hợp đang hoàn thiện](report/BAO_CAO_CHU_DE_5.md).

P0/P1 là việc cơ sở; P2/OPT01 là tùy chọn. Mỗi người tự phối hợp cách làm để hoàn thành nhiệm vụ và bàn giao đúng hạn. Giữ ngày mục tiêu để đối chiếu, chỉ điền ngày thực tế theo việc đã xảy ra. Hạn hoàn thiện/nộp là 08/12/2026 theo thông báo TV1 ngày 04/12; kênh và giờ nộp cụ thể chưa được cung cấp.

M01/M02/M03 đã chốt kỹ thuật. M04 đã đủ đầu vào mở rộng/đối soát, còn cần checklist chốt mốc. M05 còn chờ phần nhóm; một máy/venv mới không thay cho ba thành viên tự chạy. Hub 4-app đã được kiểm chứng riêng.

## 4. Chạy bản ghép hiện tại trên PowerShell

Các lệnh dưới chạy từ thư mục dự án có dependencies trong `.venv`:

```powershell
./.venv/Scripts/python.exe -m pytest -q
./.venv/Scripts/python.exe scripts/run_scenarios.py --profile both
./.venv/Scripts/python.exe scripts/run_scenarios.py --profile p2p_4app
./.venv/Scripts/python.exe scripts/run_dup01.py
```

`both` chạy P2P 3-app và Hub 3-app tuần tự. Scenarios dùng DB/cổng tạm, tự dừng/reset và ghi bằng chứng. DUP01 dùng TestClient trong tiến trình, không thay kiểm thử qua cổng mạng. Runner đã hỗ trợ hub_4app sau PR #22; có thể chạy riêng bằng `python scripts/run_scenarios.py --profile hub_4app`.

Chạy thủ công baseline Hub; có thể đổi profile thành `p2p_3app` hoặc `p2p_4app`:

```powershell
./.venv/Scripts/python.exe scripts/run_cluster.py start --profile hub_3app
./.venv/Scripts/python.exe scripts/run_cluster.py status --profile hub_3app
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8001/registrations -ContentType application/json -Body '{"student_id":"SV001","course_code":"THHT01","semester":"2026-1"}'
./.venv/Scripts/python.exe scripts/run_cluster.py stop --profile hub_3app
./.venv/Scripts/python.exe scripts/reset_demo.py --profile hub_3app --yes
```

Đăng ký mới kỳ vọng 201/SUCCESS; cùng SV/môn/kỳ trả 409. Nếu cổng bận, chọn `--base-port` khác theo trợ giúp runner. Reset chỉ dùng sau stop và khi muốn bỏ dữ liệu demo; bỏ `--yes` để xem trước. Hướng dẫn cài sạch/bàn giao đủ bốn cấu hình còn chờ ENV01/GUIDE01.

## 5. Kiểm thử, bằng chứng và đóng gói

Test service/client và E2E nhánh nào do chủ trì nhánh đó cung cấp; TV3 duy trì fixture chung. Kết quả và bằng chứng theo [ma trận test](docs/TEST_MATRIX.md). Các bộ chạy có ngày khác nhau giữ nguyên số test, hash, request/response và snapshot của chính lượt đó.

Postman phải chọn đúng folder và profile sạch; xem [hướng dẫn Postman](postman/README.md). Không chạy toàn collection để thay các bước start/stop giữa ca baseline, mở rộng và lỗi.

```powershell
python scripts/check_structure.py
python scripts/analyze_plan.py --as-of 2026-12-04
```

Hai lệnh này kiểm tra cấu trúc/cú pháp và tổng hợp kế hoạch, không thay kiểm thử nghiệp vụ. [Công cụ đóng gói](docs/CHUAN_BI_DONG_GOI_TV1.md) mới là chuẩn bị PACK01; bản cuối vẫn chờ FINAL01/M05 và bước chạy bản giải nén.

## 6. Làm việc nhóm và lịch sử

Mỗi tệp có người phụ trách; đổi API phải cập nhật contract, client, mapper và test liên quan. Phần TV2/TV3 chưa triển khai giữ theo nhiệm vụ hiện tại. [GitFlow](docs/GITFLOW_TV1.md) hướng dẫn tự rà soát và commit; không cần tạo lại các nhánh đã merge.

Bản ghép 02/12 ở `78716ca`; hồ sơ M03 đã được người dùng commit local tại `6c90967`. Các chỉnh sửa hiện tại để người dùng tự commit/push. Hồ sơ có ngày 01/12 và [biên bản merge 02/12](docs/MERGE_REVIEW_20261202.md) là lịch sử, không thay trạng thái hiện hành trong kế hoạch và quyết định chốt.
