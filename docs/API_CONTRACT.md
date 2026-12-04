# API contract — phiên bản kỹ thuật 01, chốt ngày 02/12/2026

Bản chốt 02/12 đã đối chiếu với code, 180 test trong venv mới và các ca HTTP thật theo ủy quyền TV1; lượt rà soát sau có 193 test và sáu ca HTTP đạt. Mô tả triển khai dưới đây được đồng bộ ngày 03/12. Không yêu cầu chữ ký hình thức theo chỉ đạo người dùng. Thay đổi contract sau phiên bản này vẫn phải cập nhật code, test, client và mapper cùng nhau. Xem [quyết định chốt](CHOT_KY_THUAT_TV1.md).

Ngày soạn: 29/11/2026. Bản kỹ thuật đã chốt ngày 02/12; cập nhật mô tả triển khai ngày 03/12, không đổi schema/HTTP của phiên bản 01. Phân công cập nhật 30/11/2026: TV1 (nhóm trưởng) chủ trì; TV3 review chính theo kế hoạch, TV2 xác nhận phía Hub/LMS ở M01. Các bên dùng xác nhận phần liên quan trước khi đổi contract; phải cập nhật các client, mapper, test và Postman tương ứng.

## 1. Quy ước chung

- HTTP/JSON đồng bộ; cổng Academic 8001, LMS 8002, Finance 8003, Notification 8004, Hub 8000. Mỗi ứng dụng có `/health`; dữ liệu trong DB riêng.
- `event_id` và `registration_id` là chuỗi UUID do Academic sinh; ví dụ bên dưới dùng UUID giả lập cố định. Cùng một lần phân phối/replay giữ nguyên ID và payload.
- `semester`, mã SV/môn học là chuỗi; `credits` là số nguyên dương lấy từ danh mục Academic, không do client tùy ý gửi.
- Số tiền là số nguyên VND; Finance sở hữu đơn giá theo học phần/kỳ và công thức. Dữ liệu giả lập, không gửi thông báo ra ngoài.
- Timeout 2 giây mỗi lời gọi, không tự retry POST. Gọi từng đích độc lập, bắt lỗi từng đích và tiếp tục thử đích khác. Có thể gửi tuần tự trong demo; dùng cùng cách cho hai kiến trúc.
- Quy ước trạng thái tích hợp `PENDING`, `SUCCESS`, `PARTIAL`, `FAILED`; trạng thái một lần gửi `SUCCESS` hoặc `FAILED`. Không có rollback/replay tự động.
- Config `ARCH=P2P|HUB`, `ENABLE_NOTIFICATION=0|1`; trong Hub, cờ Notification chỉ được Hub dùng để chọn route.

## 2. Academic

### POST /registrations

Request:

```json
{"student_id":"SV001","course_code":"THHT01","semester":"2026-1"}
```

Academic kiểm tra SV/môn/kỳ, tra tên, số tín chỉ và người nhận trong dữ liệu giả lập. Khóa nghiệp vụ unique: `(student_id, course_code, semester)`. Sai JSON/trường/không có trong danh mục trả `422 VALIDATION_ERROR`; đăng ký trùng trả `409 REGISTRATION_EXISTS`, không gửi tích hợp lần nữa.

Bản cài TV1 dùng danh mục kỳ học Academic qua `ACADEMIC_SEMESTERS` (mặc định `2026-1,2026-2`), độc lập bảng đơn giá Finance; baseline cho phép mọi học phần trong danh mục ở mỗi kỳ đó. Request chỉ có ba trường nêu trên; trường thừa như credits/amount bị từ chối. Startup nhập students/courses từ seed vào DB Academic, không đọc DB của đích. Hai yêu cầu đăng ký trùng chạy đồng thời cũng chỉ tạo một đăng ký và một lần dispatch. Quy tắc đã có test và được chốt kỹ thuật trong API01/ACA01.

Sau khi hợp lệ, lưu đăng ký với hai UUID và trạng thái PENDING rồi gửi theo kiến trúc được chọn. Kết quả lưu vào `integration_status`; các trạng thái cuối vẫn giữ bản đăng ký để quan sát lỗi một phần.

| Trường hợp | HTTP Academic | integration_status |
|---|---:|---|
| Tất cả đích đang bật thành công | 201 | SUCCESS |
| Ít nhất một đích thành công và có đích lỗi | 200 | PARTIAL |
| Tới tầng tích hợp nhưng tất cả đích lỗi | 502 | FAILED |
| Không kết nối được Hub hoặc hết thời gian chờ Hub | 503 | FAILED |

Lựa chọn HTTP ở trên là quy ước demo; consumer cần đọc cả `integration_status`, không chỉ HTTP 2xx. Trả PARTIAL không có nghĩa học phí đã hoàn tất.

Response mẫu để lập trình (không phải kết quả đã chạy):

```json
{
  "registration_id":"b8d781a7-2000-4000-8000-000000000001",
  "event_id":"b8d781a7-1000-4000-8000-000000000001",
  "integration_status":"PARTIAL",
  "deliveries":[
    {"target":"lms","status":"SUCCESS","http_status":201,"error":null,"duration_ms":12},
    {"target":"finance","status":"FAILED","http_status":null,"error":"CONNECTION_ERROR","duration_ms":1}
  ]
}
```

Số thời gian trên chỉ minh họa định dạng, không dùng làm số liệu báo cáo. Khi Hub không truy cập được, `deliveries` có kết quả `target=hub`; không bịa ra lời gọi/response từ từng đích chưa được gọi.

### GET /registrations

Trả `200 {"items":[...]}`. Hỗ trợ lọc `registration_id` hoặc `event_id`; mỗi item có các mã, dữ liệu đăng ký và `integration_status`. `GET /students` có thể thêm để xem seed, không bắt buộc cho luồng tích hợp.

## 3. Sự kiện chuẩn Academic → Hub

```json
{
  "event_id":"b8d781a7-1000-4000-8000-000000000001",
  "event_type":"COURSE_REGISTERED",
  "registration_id":"b8d781a7-2000-4000-8000-000000000001",
  "occurred_at":"2026-12-03T09:00:00+07:00",
  "payload":{
    "student_id":"SV001",
    "student_name":"Sinh viên giả lập 01",
    "course_code":"THHT01",
    "credits":3,
    "semester":"2026-1",
    "notification_recipient":"sv01@demo.example"
  }
}
```

Tên canonical `student_name` ở event được **ánh xạ** thành `full_name` trong LMS. Đây là hai schema khác nhau, không dùng hai tên thay thế lẫn nhau trong cùng API. Recipient có từ baseline ba app dù Notification chưa bật. Không thêm học phí vào event chỉ để tạo thông báo.

## 4. API đích và mapping

Mọi payload đích có `event_id` và `registration_id`. Các JSON rút gọn sau dùng `<event_id>`/`<registration_id>` làm ký hiệu thay bằng UUID thực khi test.

### LMS: POST /enrollments

```json
{"event_id":"<event_id>","registration_id":"<registration_id>","learner_code":"SV001","class_id":"THHT01","full_name":"Sinh viên giả lập 01","semester":"2026-1"}
```

Mapping: student_id → learner_code; course_code → class_id; student_name → full_name; giữ kỳ học và hai ID. LMS không biết URL/logic Finance.

`201` khi tạo mới; `200` khi nhận lặp hợp lệ; response gồm `enrollment_id`, các ID và `status=ENROLLED`. `GET /enrollments` trả `200 {"items":[...]}`, lọc theo registration_id/event_id.

### Finance: POST /invoices

```json
{"event_id":"<event_id>","registration_id":"<registration_id>","payer_id":"SV001","course_ref":"THHT01","credits":3,"semester":"2026-1"}
```

Mapping student_id → payer_id; course_code → course_ref; giữ credits/kỳ/ID. Finance tra đơn giá, ví dụ giả lập 500000 VND/tín chỉ rồi tính 1500000 VND. Đây là giá minh họa, không phải giá học phí thật.

`201` khi mới, `200` khi nhận lặp hợp lệ; response gồm `invoice_id`, các ID, `unit_price`, `amount`, `currency=VND`, `status=CREATED`. Thiếu đơn giá trả `422 PRICE_NOT_FOUND`; đầu vào sai trả `422 VALIDATION_ERROR`. `GET /invoices` trả items và hỗ trợ lọc ID.

### Notification: POST /notify

```json
{"event_id":"<event_id>","registration_id":"<registration_id>","recipient":"sv01@demo.example","channel":"mock","content":"Đã ghi nhận yêu cầu đăng ký THHT01, kỳ 2026-1."}
```

Mapper lấy recipient từ event; content được tạo bằng dữ liệu đăng ký, không phụ thuộc hóa đơn đã thành công. Chỉ chấp nhận channel `mock` trong demo. `201` khi mới, `200` khi nhận lặp hợp lệ; response có `notification_id`, các ID, `status=SIMULATED`. `GET /notifications` trả items và hỗ trợ lọc ID.

## 5. Quy tắc nhận lặp tại các đích

- Mỗi đích có ràng buộc unique cho event_id; LMS/Finance còn bảo vệ registration_id để không tạo hai kết quả cho cùng đăng ký.
- Cùng event_id và cùng nội dung nghiệp vụ: trả 200 và bản ghi cũ, không tăng số bản ghi. So sánh payload sau chuẩn hóa, không phụ thuộc thứ tự khóa JSON.
- Cùng event_id nhưng nội dung nghiệp vụ khác, hoặc registration_id đã thuộc event khác: trả `409 EVENT_CONFLICT`.
- Không suy ra exactly-once trên toàn hệ thống. Retry/replay nếu bổ sung sau phải dùng lại ID, kiểm tra payload và có test riêng.

## 6. Hub

### POST /events/register

Nhận event mục 3; event_type không hỗ trợ/thiếu dữ liệu trả 422, chưa gọi đích. Các route bật được xác định tại Hub. Mapper LMS/Finance/Notification chỉ đổi payload; không truy vấn DB ứng dụng khác.

Trả `200` khi SUCCESS hoặc PARTIAL; `502` khi tất cả đích thất bại. Response gồm event_id, registration_id, integration_status và deliveries như mẫu Academic. Academic nhận SUCCESS rồi trả 201 cho đăng ký mới; PARTIAL/FAILED theo bảng mục 2.

Hub gửi lại cùng event khi được gọi lặp để các đích áp dụng idempotency; nhật ký giữ các lần thử. Không triển khai cache kết quả Hub gây hiểu nhầm rằng các đích chưa xử lý nhưng đã thành công.

Lỗi riêng từng lời gọi dùng `CONNECTION_ERROR`, `TIMEOUT`, hoặc mã lỗi đích. `http_status` là mã thật của đích nếu có, null nếu chưa nhận được HTTP response. Các đích khác vẫn được thử gửi. Timeout Academic chờ Hub phải đủ cho tổng ngân sách các đích bật cộng phần dự phòng; không dùng 2 giây cho cả Hub khi Hub có thể gọi tuần tự ba đích, mỗi đích 2 giây. Đề xuất chờ Hub 8 giây, cùng chính sách gửi đích cho P2P và Hub.

### GET /logs?event_id=...

Trả `200 {"items":[...]}`; mỗi item có event_id, target, status, http_status, error, duration_ms, timestamp. Không tính request quan sát log là quan hệ tích hợp nghiệp vụ mới.

### Interface logger giữa TV2 và TV3

```text
record_delivery(event_id, target, status, http_status, error, duration_ms) -> None
list_deliveries(event_id=None) -> list[dict]
```

TV3 sở hữu module lưu/truy vấn; TV2 sở hữu endpoint và lời gọi logger. Timestamp do logger sinh. Lỗi ghi log phải được ghi ra stderr và phản ánh rõ giới hạn quan sát, không làm bỏ qua gửi đến đích khác.

## 7. Lỗi, tình huống ngoại lệ và phục hồi

Lỗi validation/conflict có dạng `{"error":{"code":"...","message":"..."}}`; nếu đã sinh ID thì kèm registration_id/event_id. Không trả stack trace làm response người dùng. Chi tiết debug nằm ở log.

Khi Finance dừng, đăng ký Academic, ghi danh LMS và Notification có thể đã tồn tại; trạng thái PARTIAL phản ánh đúng điều đó. Khi Hub dừng, yêu cầu Academic vẫn có thể được lưu ở FAILED, đích không nhận tin mới. Tắt/bật lại dịch vụ không tự tạo hóa đơn/thông báo còn thiếu. Việc gửi lại là thao tác kiểm thử có kiểm soát với cùng sự kiện; không có endpoint phục hồi tự động trong phạm vi tối thiểu.

API01 đã Hoàn thành theo quyết định chốt kỹ thuật. Nếu đổi quy tắc, cập nhật code, test, client/mapper và tài liệu tương ứng; không ghi thêm yêu cầu ký xác nhận hình thức.

## 8. Trạng thái triển khai hiện hành

Academic/config/client, LMS, Finance, Notification, Hub/logger và runner/fixture đã có code/test; P2P 3-app, Hub 3-app và P2P 4-app đã có bằng chứng HTTP thật. E2EP/E2EH, LOG01, EXTP/FAILP và các sản phẩm đã chốt không còn chờ triển khai baseline.

Academic ở ARCH=HUB chỉ biết Hub, không giữ danh sách đích. Route/mapper Hub có LMS/Finance; khi ENABLE_NOTIFICATION=1 thêm Notification với recipient/channel/content/event_id/registration_id và ACK SIMULATED. Nếu envelope Hub không khớp ID, deliveries rỗng/lặp target hoặc trạng thái sai, Academic lưu FAILED và trả 502 với một delivery target=hub; không bịa lần gửi đến đích.

Hub và P2P đều kiểm tra ACK HTTP 2xx: JSON object, hai ID khớp, ID bản ghi không rỗng và trạng thái nghiệp vụ đúng. `{"ok":true}` không phải ACK hợp lệ. Hub logger dùng SQLite; fallback bộ nhớ chỉ là cơ chế chẩn đoán khi logger không dùng được, không thay bằng chứng LOG01.

## 9. Cấu hình và ghép nối

`load_settings()` đọc môi trường, không tự nạp `.env`. `*_BASE_URL` là alias của `*_URL`; `DEMO_DATA_DIR` ưu tiên hơn `RUNTIME_DIR`. Helper `common/Set-DemoProfile.ps1` đặt URL/alias và các DB path riêng trong từng terminal; helper không thay runner start/stop/reset. Xem [hướng dẫn ghép nối](HUONG_DAN_GHEP_NOI.md).

`TARGET_TIMEOUT_SECONDS` dùng cho P2P; Hub dùng `HUB_TARGET_TIMEOUT`, mặc định đều 2 giây. Khi đổi, đặt cùng giá trị để đối chiếu; `HUB_TIMEOUT_SECONDS` mặc định 8 giây, đủ ngân sách các đích bật và dự phòng. Đây là connect/read timeout, không phải cam kết thời lượng tuyệt đối cho mọi giao dịch.

`data/examples` là mẫu contract. Delivery luôn có target/status/http_status/error/duration_ms, kể cả error=null hoặc http_status=null. Không có HTTP response dùng TIMEOUT/CONNECTION_ERROR/REQUEST_ERROR; response 2xx sai contract dùng INVALID_RESPONSE và giữ mã HTTP thật. Envelope Hub sai dùng INVALID_HUB_RESPONSE; HTTP lỗi không có error.code dùng HTTP_<status>.

Phân biệt Academic từ chối kỳ ngoài catalog (422 trước dispatch) với Finance thiếu đơn giá (422/PRICE_NOT_FOUND tại đích, Academic vẫn tổng hợp kết quả các đích). Các bộ bằng chứng gốc giữ nguyên hash và metadata; EXTH đã ghép và kiểm chứng ngày 03/12; CMP01 đã review đạt; FAILH và các công việc TV2/TV3 còn thiếu tiếp tục theo kế hoạch.


### Bổ sung kiểm tra cấu hình và đối soát ngày 04/12

URL/BASE_URL phải trùng nhau sau khi bỏ dấu / cuối; URL phải là HTTP(S) hợp lệ. Hub dùng cùng bộ phân giải URL với config chung và công cụ đối soát. `HUB_TARGET_TIMEOUT` phải hữu hạn và dương; `ENABLE_NOTIFICATION` chỉ nhận 0/1. Khi bật Notification, cấu hình phải có route Notification đang hoạt động. Hub kiểm tra cấu trúc tất cả route và URL đích trước lời gọi đầu tiên; cấu hình sai trả `HUB_CONFIG_ERROR`, không gửi một phần trước khi phát hiện URL/route sai. Mapper/ACK lỗi của từng đích vẫn được báo qua delivery tương ứng.

Đối soát không chỉ kiểm hai ID: cần ID bản ghi đích, họ tên/trạng thái ENROLLED của LMS, trạng thái CREATED/currency VND/số tiền của Finance và ID thông báo. Dữ liệu API phải có `items` là danh sách object; event_id hoặc registration_id lặp ở Academic/đích là lỗi đối soát. Notification khởi tạo DB trong lifespan khởi động ứng dụng, không tạo DB chỉ vì import module. Chi tiết và bằng chứng ở [rà soát sâu](RA_SOAT_SAU_TOAN_BO_20261204.md). Schema HTTP nghiệp vụ không thay đổi.
