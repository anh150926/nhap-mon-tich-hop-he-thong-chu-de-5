# Hướng dẫn ghép nối Academic, LMS, Finance và Hub

**Kết quả rà soát mới nhất:** 162 test đạt; Newman baseline 20/20, EXTP 10/10, FAILP 8/8. Các số liệu/gói trước được giữ làm lịch sử; xem [biên bản rà soát](RA_SOAT_TV1_20261201.md) để biết nguồn kiểm chứng mới.

Phiên bản bàn giao TV1 ngày 01/12/2026, nền develop 506876d. Gói baseline mới ở feature/e2ep-kiem-thu-p2p, chưa commit/push. Dùng cùng [API contract](API_CONTRACT.md); kết quả mới và việc còn thiếu ở [review TV1](REVIEW_TV1_MOC_0312.md). Không thay xác nhận reviewer hoặc M03.

## 1. Trạng thái có thể chạy

| Thành phần | Hiện có | Đầu vào/điểm nối |
|---|---|---|
| Academic — TV1 | API, DB/catalog, P2P và Hub client, unit/HTTP smoke | Chỉ nhận student_id/course_code/semester; tự sinh hai UUID |
| LMS — TV2 | API/repository và bản sửa nhận trùng đồng thời | POST /enrollments và GET theo ID; P2P thật đã đối soát |
| Hub — TV2 | Router/mapper/API đã siết validation/ACK và ghép logger | POST /events/register; GET /logs; E2EH chờ TV2 bàn giao |
| Finance — TV3 | Đã cài, P2P thật tạo hóa đơn đúng | Còn finding replay sau khi bỏ đơn giá hiện tại |
| Notification — TV3 | Service mock độc lập và test; TV1 đã nối adapter P2P ở gói sau baseline | EXTP/FAILP có bằng chứng kỹ thuật, chờ review; route Hub/EXTH chưa bàn giao |
| Logger/runner/fixture — TV3 | Logger thật đã có; runner/fixture ban đầu chưa đạt lifecycle | Xem lỗi stop/reset/UTF-8 và ghép E2E00 trong review TV1 |

TV1 đã có baseline P2P SUCCESS với Finance thật, chờ review. HTTP PARTIAL cũ vẫn là ca lỗi riêng; test mock hoặc dữ liệu mẫu không thay bằng chứng E2E. Harness P2P riêng không nghiệm thu runner/fixture chung.

## 2. Nạp cấu hình thống nhất cho mọi terminal

Từ thư mục dự án, dot-source helper trong **từng terminal dịch vụ**:

```powershell
. ./common/Set-DemoProfile.ps1 -Profile p2p_3app
```

Để dùng đường Hub, dùng `-Profile hub_3app`. Cùng profile thì mọi terminal dùng cùng thư mục runtime, nhưng mỗi service vẫn có DB riêng. Helper chỉ đặt môi trường của terminal hiện tại, không khởi chạy/kill/reset dịch vụ, không đọc `.env` và không tự tạo dữ liệu. Đổi profile sau khi đã start server không thay môi trường của tiến trình cũ; phải stop/start đúng service.

| Biến | Quy ước |
|---|---|
| ARCH, ENABLE_NOTIFICATION | Suy từ profile; Hub sở hữu cờ chọn route, Academic/HUB không giữ danh sách đích |
| DEMO_PROFILE | Một trong p2p_3app/p2p_4app/hub_3app/hub_4app |
| RUNTIME_DIR, DEMO_DATA_DIR | Cùng đường dẫn tuyệt đối runtime/<profile>; tránh Academic và LMS ghi khác thư mục |
| *_URL, *_BASE_URL | Đặt cùng URL để tương thích Academic và Hub hiện tại |
| ACADEMIC_DB_PATH, LMS_DB_PATH | Đường dẫn riêng đã được hai service hiện tại hỗ trợ |
| FINANCE_DB_PATH, NOTIFICATION_DB_PATH | Hai service đã hỗ trợ DB riêng; không dùng một DB chung |
| HUB_LOG_DB_PATH | Tên đường dẫn bàn giao cho LOG01 của TV3, mặc định hub_logs.db trong profile |
| TARGET_TIMEOUT_SECONDS, HUB_TARGET_TIMEOUT | Mặc định 2; giữ bằng nhau khi so sánh P2P/Hub |
| HUB_TIMEOUT_SECONDS | Mặc định 8; đủ ngân sách ba đích tuần tự và dự phòng |
| SEED_FILE | File seed chung; mỗi app chỉ nhập phần dữ liệu mình sở hữu |

Đã kiểm tra bốn profile và URL alias/đường dẫn Academic–LMS tại [profile_checks.json](../evidence/integration_review_20261201/profile_checks.json). Bốn profile cấu hình được không có nghĩa EXTP/EXTH đã triển khai.

Nếu cần hai cụm song song để tránh ca tắt Finance/Hub ảnh hưởng nhau:

```powershell
. ./common/Set-DemoProfile.ps1 -Profile hub_3app -BasePort 18000
```

Hub/LMS/Academic/Finance/Notification lần lượt ở base+0/+2/+1/+3/+4; cần đổi --port của từng lệnh uvicorn theo cùng base. Giữ cùng profile ở hai cụm sẽ trùng DB: nếu thử song song P2P và Hub, dùng hai profile khác nhau; không chạy hai cụm cùng profile trên cùng DB.

## 3. Các lệnh start phần đã có

Nạp cùng profile ở mỗi terminal trước các lệnh sau. Mặc định BasePort=8000:

```powershell
# Terminal LMS
./.venv/Scripts/python.exe -m uvicorn services.lms.app:app --host 127.0.0.1 --port 8002

# Terminal Hub, chỉ cần khi thử hub_3app
./.venv/Scripts/python.exe -m uvicorn hub.app:app --host 127.0.0.1 --port 8000

# Terminal Finance
./.venv/Scripts/python.exe -m uvicorn services.finance.app:create_app --factory --host 127.0.0.1 --port 8003

# Terminal Academic
./.venv/Scripts/python.exe -m uvicorn services.academic.app:app --host 127.0.0.1 --port 8001
```

Trong P2P không cần start Hub. Finance dùng factory create_app; lệnh trên đã được chạy trong harness E2EP. Notification đã có app riêng nhưng chưa nối vào baseline này. Runner chung còn cần TV3 sửa trước khi dùng làm điều kiện nghiệm thu; xem bàn giao TV1 để chạy test bằng cụm tạm riêng.

## 4. Payload/ACK để các bên dùng trực tiếp

[data/examples](../data/examples/README.md) có canonical event và bảy mẫu bổ sung. Tất cả là ví dụ contract, **không phải response đã chạy**. ID trong request/ACK/envelope phải được giữ nguyên:

| Tệp | Bên gửi → nhận | Ý nghĩa |
|---|---|---|
| registration_request.json | Caller → Academic | Đúng ba trường đầu vào |
| academic_event.json | Academic → Hub | Canonical event có tên/tín chỉ/recipient ngay từ baseline |
| lms_request.json | Academic P2P hoặc mapper Hub → LMS | learner_code/class_id/full_name |
| finance_request.json | Academic P2P hoặc mapper Hub → Finance | payer_id/course_ref/credits; không gửi amount/unit_price |
| lms_response_created.json | LMS → caller tích hợp | enrollment_id, hai ID, ENROLLED |
| finance_response_created.json | Finance → caller tích hợp | invoice_id, hai ID, unit_price/amount/currency, CREATED |
| hub_response_success/partial/failed.json | Hub → Academic | Envelope ID, trạng thái và deliveries |

Hub trả HTTP 200 cho SUCCESS/PARTIAL, 502 cho FAILED. Academic đổi SUCCESS của đăng ký mới thành 201; PARTIAL thành 200; FAILED toàn đích thành 502. Không nhận được HTTP từ Hub thì Academic 503 với một delivery target=hub, không tự tạo kết quả từng đích.

Delivery phải có đủ target/status/http_status/error/duration_ms. SUCCESS cần HTTP 2xx, error=null; TIMEOUT/CONNECTION_ERROR không có HTTP response nên http_status=null. Target thuộc routing của Hub; Academic kiểm tra envelope và tính nhất quán, không hard-code route hoặc bật Notification hộ Hub.

`tests/test_handoff_contract.py` đối chiếu mẫu với model thật và mapper Hub, đồng thời kiểm tra adapter P2P cho cả ba học phần có cùng kết quả mapping mà không dùng chung code adapter.

## 5. Kiểm tra nhanh bằng Postman/Newman

Import `postman/p2p.postman_collection.json` và environment p2p_3app. Folder mới **P2P baseline 3 app — TC-01 + TC-09** có 20 request, bao gồm đối soát hóa đơn và yêu cầu DB đầu vào mới/rỗng. Đã chạy Newman 20/20 với ba service thật. Folder **Academic smoke — không thay baseline E2EP** cũ có 7 request, giữ để tái lập bước bàn giao trước; không trộn kết quả hai folder. Không xóa DB đang dùng để chữa test.

Các ID được lưu vào biến collection smoke_event_id/smoke_registration_id; chúng khác biến event_id trống của environment nên tránh việc environment che mất ID vừa lấy. Postman environment không tự cấu hình server. Nếu đổi port bằng helper thì đổi URL environment tương ứng.

Đã chạy Newman thực sự với Academic/LMS trên localhost, Finance không có dịch vụ: 7 request, 7 post-response test đạt. Xem [newman.txt](../evidence/integration_review_20261201/newman.txt) và [newman.json](../evidence/integration_review_20261201/newman.json). Không có GET hóa đơn trong smoke này nên không dùng nó thay nghiệm thu TC-01. Khi Finance sẵn sàng, TV1 bổ sung folder baseline/đối soát hóa đơn riêng.

Nếu đã cài Newman, cú pháp chạy collection v2.1:

```powershell
newman run postman/p2p.postman_collection.json -e postman/environments/p2p_3app.postman_environment.json
```

Tham khảo [Newman](https://learning.postman.com/docs/collections/using-newman-cli/installing-running-newman) và [biến collection trong script](https://learning.postman.com/docs/tests-and-scripts/write-scripts/postman-sandbox-reference/pm-variables). Newman là công cụ kiểm thử collection v2.1, không thêm vào requirements Python của backend.

## 6. Trình tự ghép nối để không chặn nhau

1. TV2 xử lý các lỗi Hub/LMS đã tái hiện và review contract/config/client TV1. TV3 ưu tiên Finance + seed giá + test độc lập.
2. TV1 nhận Finance thật để chạy P2P đủ ba app và lưu snapshot E2EP. TV2 ghép Finance/logger thật để chạy E2EH; baseline hai nhánh được chốt riêng.
3. TV3 bàn giao runner/fixture/health/reset và logger bền vững; mỗi người tự viết assertion nhánh mình. Không dồn toàn bộ E2E cho TV3.
4. TV3 cài Notification service độc lập. Sau baseline từng nhánh, TV1 thêm adapter P2P, TV2 thêm route/mapper Hub và lưu diff thực tế.
5. Đối soát qua GET API, chạy lỗi một phần/Hub dừng theo cụm tách biệt hoặc tuần tự, rồi mới chốt báo cáo/cài sạch/đóng gói.

Một nhánh đủ đầu vào được làm tiếp mà không chờ họp tổng hợp M03/M04; vẫn giữ reviewer và snapshot trước mở rộng. Bản ghép báo cáo dùng chương 1–2/contribution TV1, không suy số liệu thử nghiệm từ ảnh thiết kế hoặc số test pass.

## Cập nhật baseline TV1 ngày 01/12 sau khi Finance được bàn giao

TV1 đã có 6 test P2P ba tiến trình thật, 20 request/assertion Newman đạt và toàn suite 139 test đạt. Xem [bàn giao TV1](BAN_GIAO_TV1_20261201.md) và [review TV1](REVIEW_TV1_MOC_0312.md). P2P01 chờ TV2 review, E2EP chờ TV3 review/ghép E2E00; chưa xác nhận M03. Các mô tả Finance/logger/Notification chưa cài hoặc Hub/LMS còn bốn finding ở phần trước là lịch sử lần bàn giao đầu; Finance/Notification/logger đã có source, bốn finding Hub/LMS đã sửa. RUN01/E2E00/DUP01 và chỉnh DOC01 còn chờ các chủ việc. Phần này mô tả thời điểm baseline đầu; EXTP/FAILP hiện đã có bằng chứng kỹ thuật ở gói mới phía dưới.

## Cập nhật gói làm sớm P2P

TV1 đã có EXTP/TC-03 và FAILP/TC-06 sau baseline đóng băng: suite mới 162 test đạt, Newman EXTP 10/10 và FAILP 8/8. Dùng profile p2p_4app và chạy Notification :8004 cùng ba app; chưa có Hub extension. Folder EXTP cần Finance khỏe; FAILP cần Finance dừng trước và khôi phục sau. Harness riêng và `tests/run_p2p_baseline.py --phase extension` thu evidence tự động; RUN01/E2E00 chung vẫn chờ TV3. Các mô tả 'chưa nối Notification' phía trên là trạng thái gói baseline trước; xem docs/TV1_LAM_SOM_20261201.md và evidence/tv1_final_review/20261201/extension/run.json để biết hiện tại. Reviewer/mốc chung chưa tự xác nhận.
