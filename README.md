# Bài tập lớn — Nhập môn Tích hợp Hệ thống (RIPT1305)

**Bản ghép ngày 02/12/2026:** Đã tích hợp bảy nhánh Finance, runner, Hub baseline, Postman Hub, QA/REP02, E2E00 và DUP01; **180 test và 50/50 kiểm tra Newman đạt**. Xem [phân tích/sửa lỗi và kết quả](docs/MERGE_REVIEW_20261202.md). Số liệu 01/12 bên dưới là lịch sử; không thay kết quả bản ghép mới.

## Chủ đề 05: So sánh Point-to-Point và Hub-and-Spoke trong EAI

Nhóm 3 người xây dựng mô hình đăng ký học phần với Academic, LMS và Finance; chạy cùng một nghiệp vụ qua hai kiến trúc, sau đó bổ sung Notification và kiểm tra lỗi Hub.

**Lịch sử bàn giao 01/12/2026:** TV1 có baseline P2P ba app đóng băng trước, bản mở rộng Notification EXTP và ca Finance lỗi FAILP đã chạy kỹ thuật. Suite hiện tại 162 test đạt; Newman EXTP 10/10, FAILP 8/8. [Gói làm sớm](docs/TV1_LAM_SOM_20261201.md) ghi nguồn/diff/evidence và phần còn chờ reviewer. Hub extension, RUN01/E2E00/DUP01/CMP01 và các mốc chung chưa tự nghiệm thu. REP01 đã bổ sung hình và nội dung; PACK01 mới chuẩn bị công cụ/bản nháp, chưa nộp.

**Hồ sơ đến hết 03/12:** [Checklist 22 việc, baseline và phần cần nhóm xác nhận](docs/NGHIEM_THU_DEN_0312.md). Kế hoạch được cập nhật theo bằng chứng 02/12; chưa tự ký nghiệm thu hoặc điền ngày hoàn thành.

**Bắt đầu tại:** [bản đồ cấu trúc](docs/CAU_TRUC_DU_AN.md) và [hướng dẫn TV1/TV2/TV3](docs/HUONG_DAN_BAT_DAU.md).

**Ghép nối sau rà soát 01/12:** dùng [hướng dẫn chung](docs/HUONG_DAN_GHEP_NOI.md). Bốn lỗi Hub/LMS cũ đã sửa; [review TV1 mới](docs/REVIEW_TV1_MOC_0312.md) tách lỗi runner/reset/replay Finance còn tồn tại khỏi baseline P2P đã chạy đạt. Không dùng tổng số test để tự xác nhận các file E2E/DUP còn khung.

- Lịch ban đầu: 28/11–08/12/2026; kế hoạch điều chỉnh ngày 29/11/2026.
- 08/12 là mốc nội bộ kế thừa từ kế hoạch trước. Hai ảnh đề chưa xác nhận hạn nộp chính thức; TV1 xác minh ở M01 và điều chỉnh lịch nếu cần.
- TV1 là nhóm trưởng; TV2 và TV3 là ký hiệu chờ thay tên thật của thành viên. TV1 chủ trì thêm API contract; tổng công sức dự kiến 31,25 giờ, nhỉnh khoảng 5,04% so với TV2 và TV3 (cùng 29,75 giờ). Xem [phân công chi tiết](docs/PHAN_CONG_CONG_BANG.md).
- Form đăng ký được giữ để nhóm tự kiểm tra: https://forms.gle/dAgbeoGXz3dBVdDK7. Tài liệu này không xác nhận Form đã được gửi.

## 1. Phạm vi và lựa chọn của nhóm

Các yêu cầu từ đề: trao đổi dữ liệu thật giữa ứng dụng độc lập; hai kiến trúc chạy cùng luồng nghiệp vụ; thêm Notification và chỉ ra thay đổi; hai sơ đồ; bảng số kết nối thực tế và quy luật tăng; kiểm tra Hub tạm ngừng; báo cáo, mã/config/dữ liệu giả lập, hướng dẫn chạy và bằng chứng kiểm thử. Mọi thành viên phải hiểu toàn bộ demo.

Lựa chọn triển khai của nhóm: Python 3.12, FastAPI, HTTP/JSON đồng bộ, SQLite riêng cho từng service, Postman và pytest. Đây không phải bộ công nghệ bắt buộc của đề. Phiên bản dependencies cụ thể sẽ được chốt sau khi chạy thật ở ENV01.

Notification chỉ ghi nhận gửi giả lập, không gửi email/SMS thật. Không triển khai giao diện lớn, xác thực, Docker, RabbitMQ, HA hoặc giao dịch phân tán trong phạm vi cốt lõi. Đo latency là OPT01, có thể bỏ khi thiếu thời gian.

## 2. Luồng nghiệp vụ và nguyên tắc chung

1. Academic nhận `student_id`, `course_code`, `semester`, kiểm tra dữ liệu và lưu đăng ký với mã định danh.
2. Academic tạo sự kiện có sẵn tên người học, số tín chỉ và người nhận thông báo giả lập.
3. P2P: Academic ánh xạ payload rồi gọi LMS và Finance trực tiếp. Hub: Academic chỉ gửi sự kiện đến Hub; Hub ánh xạ và định tuyến.
4. Finance tự tra đơn giá và tính `amount = credits × unit_price`. Hub và Academic không sở hữu công thức/đơn giá học phí.
5. Khi mở rộng, thêm Notification để thông báo **đã ghi nhận yêu cầu đăng ký**, không khẳng định học phí đã xử lý thành công.
6. Lưu kết quả riêng từng đích: `SUCCESS`, `PARTIAL` hoặc `FAILED`. Một đích lỗi không ngăn việc thử gửi đến các đích khác. Không có tự động retry POST, replay hay rollback liên ứng dụng trong bản tối thiểu.

Contract và quy tắc HTTP chi tiết: [docs/API_CONTRACT.md](docs/API_CONTRACT.md). Đây là bản dự thảo chờ nhóm review ở API01, không phải biên bản đã chốt.

## 3. Thành phần và quyền sở hữu tệp

| Thành phần | Cổng | Dữ liệu riêng | Chủ trì |
|---|---|---|---|
| Academic | 8001 | `academic.db` | TV1; gồm `p2p_client.py` và `hub_client.py` |
| LMS | 8002 | `lms.db` | TV2 |
| Finance | 8003 | `finance.db` | TV3 |
| Notification | 8004 | `notification.db` | TV3 |
| Hub Router/Transformers/API | 8000 | Đọc/ghi qua module logger | TV2: `hub/app.py`, `router.py`, `routes.json`, `transformers.py` |
| Hub Logger | Dùng trong Hub | `hub_logs.db` | TV3: `hub/logger.py`; interface chốt với TV2 |
| Config/HTTP client cơ bản | — | — | TV1 |
| Script chạy/reset và khung E2E | — | — | TV3; mỗi người viết test của phần mình |

Chế độ cấu hình dự kiến thống nhất: `ARCH=P2P` hoặc `ARCH=HUB`; `ENABLE_NOTIFICATION=0` hoặc `1`. Trong kiến trúc Hub, cờ Notification chỉ điều khiển Hub; không đổi Academic để thêm đích. Không tiếp tục dùng lẫn `MODE=P2P_3APP`, `MODE=HUB`, `MODE=HUB_4APP`.

## 4. Kế hoạch và cách theo dõi

- [Excel theo dõi chính](plan/IMPLEMENTATION_PLAN.xlsx): ba sheet `KeHoachChiTiet`, `TongHopPhanCong`, `DieuPhoiTienDo`; có ưu tiên từng việc, giờ chủ trì/review/chuẩn bị, đầu vào bắt đầu/nghiệm thu, công việc song song, cách xử lý trễ và ngày thực tế.
- [CSV UTF-8 BOM](plan/IMPLEMENTATION_PLAN.csv): cùng các dòng công việc, dùng để nhập Sheets/Excel.
- [Markdown](plan/IMPLEMENTATION_PLAN.md): cùng dữ liệu công việc, thêm mốc và hướng dẫn đọc.
- [Phân tích yêu cầu](docs/PHAN_TICH_YEU_CAU_CHU_DE_5.md), [phân công](docs/PHAN_CONG_CONG_BANG.md), [ma trận test](docs/TEST_MATRIX.md), [đề cương báo cáo](report/DE_CUONG_BAO_CAO.md).

P0 là đầu việc mở đường hoặc bảo vệ mốc đang cần; P1 vẫn cần hoàn thành nhưng có thể xếp lại theo đầu vào/khả dụng; P2 là tùy chọn. P0/P1 đều thuộc cơ sở. Ưu tiên không phân loại độ khó hay yêu cầu đề. P1 đang chặn mốc có thể tạm nâng P0 kèm lý do; từng việc có giải thích riêng.

Công sức gồm giờ chủ trì, review chéo và việc chung. Giờ chuẩn bị nằm trong giờ chủ trì, không cộng thêm; giờ review tính cho reviewer. Dòng ALL tính giờ cho mỗi thành viên, tổng nhóm tính đủ ba người. Rà tải mỗi ngày và ở M03; không chỉ so số dòng công việc. OPT01 nếu làm chia 0,5 giờ/người, tách khỏi cơ sở.

Excel là bản theo dõi chính; khi đổi chủ trì, lịch, trạng thái hoặc nội dung, cập nhật CSV/Markdown trong cùng lần bàn giao. Không sửa tay các công thức tổng hợp. Ô ngày rà soát ở `TongHopPhanCong!B2` điều khiển số việc quá hạn; cập nhật khi họp tiến độ. Chỉ đánh dấu hoàn thành khi có bằng chứng và người review xác nhận; điền ngày thực tế, giữ ngày mục tiêu để đối chiếu. Cột giai đoạn không phải rào chắn tuần tự. Chi tiết [điều phối](docs/DIEU_PHOI_CONG_VIEC.md) và [sáu kịch bản giả định](plan/SCHEDULE_ANALYSIS.md).

## 5. Mốc nghiệm thu nội bộ

| Mốc | Ngày dự kiến | Bàn giao |
|---|---|---|
| M01 | 29/11 | Chốt phạm vi, contract dự thảo, interface và xác minh hạn nộp |
| M02 | 01/12 | Mục tiêu tổng hợp bốn app độc lập; không chặn viết Hub/client theo contract |
| M03 | 03/12 | Mục tiêu tổng hợp hai baseline; mỗi nhánh đã nghiệm thu/lưu snapshot được mở rộng độc lập |
| M04 | 04/12 | Tổng hợp mở rộng/diff/đối soát; ca lỗi mỗi nhánh không cần đợi mốc chung |
| — | 05/12 | Kiểm thử lỗi, môi trường cài đặt và README dùng được |
| M05 | 06/12 | Cài sạch, chạy chéo và ghi nhận lỗi thực tế |
| M06 | 07/12 | Báo cáo/gói nộp đã kiểm tra và tập bảo vệ |
| — | 08/12 | Dự phòng và nộp theo hạn/kênh đã xác nhận |

## 6. Cấu trúc thư mục đã dựng

```text
plan/         # Excel, CSV và Markdown của cùng một kế hoạch
docs/         # Yêu cầu, phân công, API contract, ma trận test, sơ đồ và diff
common/       # Config, logger và HTTP client tối thiểu
data/         # Seed giả lập và dữ liệu test
services/     # academic/, lms/, finance/, notification/
hub/          # App, router, transformers, routes và logger
scripts/      # Chạy/dừng/reset, E2E và đối soát
tests/        # Test service, mapper, logger và E2E theo kiến trúc
postman/      # Collection P2P/Hub và environment
evidence/     # Request/response, log, snapshot và bằng chứng theo TC
report/       # Đề cương, chapter riêng, phần bàn giao và bản tổng khung
runtime/      # README; dữ liệu chạy được sinh và ignore khi triển khai
```

## 7. Chạy bản ghép hiện tại trên PowerShell

Tại thư mục dự án đã có Python và dependencies trong `.venv`:

```powershell
./.venv/Scripts/python.exe -m pytest -q
./.venv/Scripts/python.exe scripts/run_scenarios.py --profile both
./.venv/Scripts/python.exe scripts/run_scenarios.py --profile p2p_4app
./.venv/Scripts/python.exe scripts/run_dup01.py
```

Hai lệnh scenarios dùng DB/cổng tạm riêng, tự dừng/reset và lưu bằng chứng dưới evidence. DUP01 kiểm tra route bằng TestClient trong tiến trình, không thay thử qua cổng mạng thật; mỗi lượt ghi thư mục mới. Hub 4-app chưa có EXTH và bị runner từ chối rõ ràng.

Chạy thủ công baseline Hub (đổi profile thành p2p_3app hoặc p2p_4app khi cần):

```powershell
./.venv/Scripts/python.exe scripts/run_cluster.py start --profile hub_3app
./.venv/Scripts/python.exe scripts/run_cluster.py status --profile hub_3app
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8001/registrations -ContentType application/json -Body '{"student_id":"SV001","course_code":"THHT01","semester":"2026-1"}'
./.venv/Scripts/python.exe scripts/run_cluster.py stop --profile hub_3app
./.venv/Scripts/python.exe scripts/reset_demo.py --profile hub_3app --yes
```

Kỳ vọng đăng ký mới 201/SUCCESS. Đăng ký lại cùng SV/môn/kỳ trả 409. Reset --yes xóa các DB giả lập đã liệt kê của đúng profile, chỉ dùng sau stop và khi muốn bỏ dữ liệu demo; bỏ --yes để xem trước. Nếu cổng bận, chọn --base-port khác và dùng cùng base-port khi status. Hướng dẫn cài sạch ENV01/GUIDE01 và M05 trên máy thành viên vẫn cần xác minh riêng.

### Phạm vi GUIDE01 còn cần hoàn thiện

README phải có lệnh đã thử thực tế cho: tạo venv/cài dependencies; nạp/reset dữ liệu; khởi chạy cả bốn cấu hình; gửi đăng ký mẫu; xem dữ liệu/log; dừng riêng Hub/Finance; chạy pytest; dừng cụm và xử lý cổng bận. Mỗi lệnh kèm kết quả kỳ vọng và môi trường đã kiểm tra.

Academic/LMS/Finance đã chạy thật trong baseline P2P; lệnh start riêng và cách thu lại evidence nằm ở bàn giao TV1. Hub/Notification/logger có code/test riêng. RUN01/E2E00 đã ghép bản sửa ngày 02/12: hỗ trợ runtime/cổng riêng, dừng có kiểm tra và reset sau dừng; harness P2P tiếp tục giữ riêng cho bộ ca TV1. `scripts/analyze_plan.py` chỉ mô phỏng lịch và `scripts/check_structure.py` chỉ kiểm tra cấu trúc/cú pháp. GUIDE01 tổng hợp bốn cấu hình là mốc ngày 05/12, trước cài sạch M05.

## 8. Làm việc nhóm

Mỗi module có một người chủ trì sửa tệp. Review chéo bằng diff và chạy thử; đổi API phải cập nhật contract, test và các bên gọi. Mỗi người viết unit/E2E cho phần mình, TV3 chỉ ghép khung chạy. TV3 tổng hợp báo cáo từ nội dung từng người để tránh cùng sửa một tệp.

Có thể dùng nhánh `feature/`, `feat/`, `test/`, `docs/` theo quy ước nhóm. Tám gói TV1 đầu đã merge vào develop; gói baseline P2P mới ở `feature/e2ep-kiem-thu-p2p`, từ nền develop 506876d. [GitFlow TV1](docs/GITFLOW_TV1.md) giữ lịch sử chia gói trước; xem bàn giao hiện tại trước khi chạy lệnh. Ghi chú chưa commit/push ở các biên bản 01/12 là lịch sử. Trạng thái ghép hiện tại xem MERGE_REVIEW_20261202.md và git log.

## 9. Điều phối khi xong sớm hoặc bị chậm

Ngày mục tiêu không cấm làm sớm. FS đủ thì kéo việc lên khi người nhận rảnh; với đầu vào nghiệm thu chưa đủ, chỉ làm phần Giờ chuẩn bị đã ghi. Client/mapper có thể dùng stub để phát triển, E2E vẫn phải chạy thật. EXTP chỉ chờ baseline E2EP và Notification; EXTH chỉ chờ baseline E2EH và Notification. M03/M04 không khóa các nhánh độc lập.

Mô phỏng dùng giả định 4 giờ/người/ngày, gồm review/họp và tính cả cuối tuần; cần chốt theo lịch học. Readiness trong Excel cập nhật theo trạng thái, nhưng ngày dự báo/kịch bản là snapshot, không tự xếp lại khi sửa ô. Đồng bộ CSV rồi chạy `python scripts/analyze_plan.py` để có báo cáo mới; script không sửa Excel/target/trạng thái hay Git. Khi có nguy cơ chậm, cập nhật dự báo/phần còn lại, tiếp tục việc độc lập, nâng ưu tiên phần đang chặn và bỏ OPT01 trước. Không tự dời hạn giảng viên.

## 10. Kiểm tra cấu trúc hiện tại

```powershell
python scripts/check_structure.py
python -m unittest discover -s tests -p test_plan_schedule.py -v
python scripts/run_cluster.py --help
```

Các lệnh trên chỉ kiểm tra cấu trúc/lịch/trợ giúp runner. API và client đã có test riêng, seed/collection đã được cập nhật; xem bàn giao TV1 và evidence/academic_core_20261201 cho phần đã chạy. Các case E2E chung còn Chưa chạy, không tự ghi đạt theo số test unit/smoke. Danh mục file theo chủ trì/mã việc ở docs/PROJECT_STRUCTURE.json.
