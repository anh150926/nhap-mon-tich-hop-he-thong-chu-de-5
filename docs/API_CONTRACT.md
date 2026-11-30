# API contract — dự thảo để nhóm chốt ở API01

Ngày soạn: 29/11/2026. Đây là thiết kế dự kiến, chưa xác nhận service đã được triển khai. Phân công cập nhật 30/11/2026: TV1 (nhóm trưởng) chủ trì; TV3 review chính theo kế hoạch, TV2 xác nhận phía Hub/LMS ở M01. Các bên dùng xác nhận phần liên quan trước khi đổi contract; phải cập nhật các client, mapper, test và Postman tương ứng.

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

Bản cài TV1 ngày 01/12/2026 dùng danh mục kỳ học Academic qua `ACADEMIC_SEMESTERS` (mặc định `2026-1,2026-2`), độc lập bảng đơn giá Finance; baseline cho phép mọi học phần trong danh mục ở mỗi kỳ đó. Request chỉ có ba trường nêu trên; trường thừa như credits/amount bị từ chối. Startup nhập students/courses từ seed vào DB Academic, không đọc DB của đích. Hai yêu cầu đăng ký trùng chạy đồng thời cũng chỉ tạo một đăng ký và một lần dispatch. Đây là bản bàn giao chờ review, chưa tự xác nhận cả nhóm đã chốt contract.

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

Các quyết định này cần được ba thành viên review ở API01 trước khi triển khai; nếu thay đổi, sửa kế hoạch và ma trận test tương ứng.

## 8. Bàn giao triển khai TV1 ngày 01/12/2026

Lõi Academic và hai client baseline đã cài theo các schema trên; xem [bàn giao TV1](BAN_GIAO_TV1_20261201.md). Cấu hình đọc biến môi trường, không tự nạp `.env`. `*_BASE_URL` là alias tương thích TV2 cho `*_URL`; `RUNTIME_DIR` là alias thư mục dữ liệu, `DEMO_DATA_DIR` ưu tiên nếu cùng đặt. `TARGET_TIMEOUT_SECONDS` dùng cho P2P; Hub TV2 dùng `HUB_TARGET_TIMEOUT`, mặc định đều 2 giây. Khi đổi, đặt cùng giá trị để so sánh công bằng; `HUB_TIMEOUT_SECONDS` phải đủ ba lần timeout lớn hơn cộng 1 giây dự phòng.

Chưa triển khai Notification trước baseline E2EP/E2EH. Academic ở ARCH=HUB không import P2P hoặc đọc URL của đích; client không hard-code tên/số lượng target hay phụ thuộc cờ Notification phía Academic. Hub sở hữu route; số đích nghiệp vụ bắt buộc cần kiểm tra ở Hub/E2E. Khi response Hub không khớp ID, deliveries rỗng/lặp target hoặc trạng thái không khớp deliveries, Academic lưu FAILED và trả 502 với một delivery target=hub. Đây là lỗi phản hồi tầng tích hợp, không bịa các lần gửi đích. HTTP smoke hiện có Finance không chạy, Hub không chạy và log fallback tạm của TV2; chưa nghiệm thu baseline ba app hay LOG01.

## 9. Chi tiết bàn giao để ghép nối

Quy trình theo terminal/profile và các biến đã đối chiếu ở [HUONG_DAN_GHEP_NOI.md](HUONG_DAN_GHEP_NOI.md). TV1 cung cấp `common/Set-DemoProfile.ps1` để dot-source cùng profile trong từng terminal: đặt cả *_URL/*_BASE_URL, RUNTIME_DIR/DEMO_DATA_DIR và DB path riêng. Helper chỉ nạp env, không thay RUN01. TV3 cần hỗ trợ FINANCE_DB_PATH/NOTIFICATION_DB_PATH/HUB_LOG_DB_PATH khi cài các module còn khung; các tên biến này là bàn giao cấu hình cần xác nhận ở API01.

data/examples có request LMS/Finance, ACK tạo mới và envelope Hub cho ba trạng thái. Đây là mẫu contract, không phải evidence thực nghiệm. Mỗi delivery phải có đủ target/status/http_status/error/duration_ms, kể cả error=null hoặc http_status=null. ACK HTTP 2xx cần JSON object, hai ID khớp, ID bản ghi không rỗng và trạng thái nghiệp vụ đúng; không coi {"ok":true} là ACK đủ. Hub hiện cần TV2 bổ sung validator ACK để đáp ứng cùng nguyên tắc với P2P.

Các lỗi phân biệt tại ranh giới: Academic kỳ không có trong catalog → 422/VALIDATION_ERROR trước dispatch; Finance thiếu đơn giá cho kỳ/học phần hợp lệ → lỗi đích 422/PRICE_NOT_FOUND, Academic vẫn giữ đăng ký và tổng hợp theo đích còn lại. Không gộp hai ca này thành một lỗi validation nguồn.

Biên nhận HTTP không có response dùng TIMEOUT/CONNECTION_ERROR/REQUEST_ERROR và http_status=null. Response 2xx không đúng contract dùng INVALID_RESPONSE và giữ mã HTTP thật. Envelope Hub sai có thể dùng INVALID_HUB_RESPONSE; HTTP lỗi không có error.code dùng HTTP_<status>. DISPATCH_ERROR chỉ ra lỗi cục bộ của Academic trước khi có kết quả hợp lệ, không được tự tạo deliveries giả cho các đích.

Những finding đã tái hiện, source hash và việc từng người cần sửa được bàn giao trong [TV2](BO_SUNG_TV2.md) và [TV3](BO_SUNG_TV3.md); đây là yêu cầu hoàn thiện code hiện có, không tự xác nhận hai thành viên đã sửa hoặc đã review.
