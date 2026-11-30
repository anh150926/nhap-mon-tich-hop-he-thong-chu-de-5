# Phần triển khai P2P gửi cho chương 4

TV1 / REP01 → TV2 / REP02. Bản bàn giao nội dung ngày 01/12/2026. Phần baseline đã có code/test; mở rộng Notification chưa triển khai. TV2 ghép các mục phù hợp vào chương 4, TV3 giữ quyền ghép báo cáo tổng.

## 1. Thành phần và thứ tự xử lý

`services/academic/app.py` tạo FastAPI với startup khởi tạo SQLite và nhập catalog Academic từ seed. `schemas.py` chỉ nhận student_id/course_code/semester, cấm trường thừa. `repository.py` kiểm tra danh mục và khóa nghiệp vụ trong giao dịch BEGIN IMMEDIATE; hai yêu cầu bằng nhau chạy đồng thời chỉ một yêu cầu tạo đăng ký và dispatch.

Đăng ký hợp lệ nhận hai UUID, timestamp UTC và một canonical event lưu cùng bản ghi PENDING. Giao dịch lưu đã kết thúc trước khi gửi HTTP, tránh giữ khóa ghi DB trong lúc chờ đích. Event giữ snapshot tên, tín chỉ, recipient tại thời điểm đăng ký. Academic không đọc bảng đơn giá hoặc DB của LMS/Finance.

Ở ARCH=P2P, app chỉ nạp `p2p_client` khi dispatch đường này. Client tạo payload riêng cho từng đích và gọi LMS rồi Finance. Ở ARCH=HUB, app chỉ nạp `hub_client`, không import client P2P hay nạp URL các đích. Kết quả tích hợp được lưu lại vào DB Academic trước khi trả response.

## 2. Mapping của baseline P2P

| Canonical event | LMS /enrollments | Finance /invoices |
|---|---|---|
| event_id, registration_id | Giữ nguyên | Giữ nguyên |
| payload.student_id | learner_code | payer_id |
| payload.course_code | class_id | course_ref |
| payload.student_name | full_name | Không gửi |
| payload.credits | Không gửi | credits |
| payload.semester | semester | semester |

`notification_recipient` có sẵn trong event nhưng chưa dùng để gọi Notification. Không gửi amount hoặc unit_price; Finance tự quyết định giá và số tiền. Các adapter P2P được cài tại Academic, không import mapper từ Hub để làm hai kiến trúc phụ thuộc chung vào cùng module chuyển đổi.

## 3. HTTP và kết quả

`common/http_client.py` thực hiện một POST với connect/read timeout rõ ràng, không retry và không theo redirect. Kết quả có status/http_status/error/duration_ms/body. Không nhận HTTP response thì http_status=null. HTTP lỗi giữ mã thật và lấy error.code nếu có; 2xx không có JSON object hợp lệ bị đánh dấu lỗi.

Client P2P còn kiểm tra ID, trạng thái nghiệp vụ và ID bản ghi trong ACK thành công của mỗi đích. JSON như {"ok":true} không đủ để báo thành công. Lỗi kết nối/timeout/ACK sai ở một đích không bỏ lần thử gửi tới đích còn lại.

| Số đích thành công | Trạng thái Academic | HTTP |
|---:|---|---:|
| 2/2 | SUCCESS | 201 |
| 1/2 | PARTIAL | 200 |
| 0/2 | FAILED | 502 |

Logger cục bộ ghi timestamp, event_id và từng kết quả ra stderr. DB giữ đăng ký cùng deliveries để GET đối soát. Khóa trùng trả 409 với ID cũ, không tạo đăng ký thứ hai hay dispatch lại. Trạng thái PARTIAL/FAILED không rollback ghi danh đã có, và không có gửi bù tự động sau khi Finance chạy lại.

## 4. Phân biệt với client Hub

Client Hub gửi nguyên event đến một endpoint /events/register; không ánh xạ LMS/Finance, không biết danh sách route và không phụ thuộc cờ Notification tại Academic. Nó kiểm tra ID, danh sách deliveries không rỗng, target không trùng, kiểu dữ liệu và tổng hợp trạng thái phù hợp HTTP. Quyết định tập đích thuộc Hub; việc thiếu một route bắt buộc phải được test ở Hub/E2E thay vì hard-code lại tại Academic.

Nếu Hub không kết nối được hoặc timeout, Academic trả 503/FAILED và chỉ ghi delivery target=hub. Nếu nhận response không hợp lệ, trả 502/FAILED. Khi Hub trả kết quả hợp lệ, Academic lưu các deliveries đó. Ca test synthetic bổ sung một target ở response chỉ chứng minh client không phụ thuộc danh sách đích, không chứng minh Notification/EXTH đã chạy.

## 5. Bằng chứng hiện tại và phần còn chờ

Các test được cung cấp tại test_academic.py, test_common.py, test_p2p_client.py và test_hub_client.py và test_academic_http.py. Transcript/JUnit nằm ở [evidence TV1](../../evidence/academic_core_20261201/). Ca HTTP thật đã chạy gồm P2P/HUB với Finance không có dịch vụ, cùng ca Academic gặp Hub không có dịch vụ; DB và cổng được tách riêng.

Các quan sát đã kiểm tra: LMS có một ghi danh; Academic giữ PARTIAL khi Finance không chạy; đăng ký trùng trả 409; Hub không chạy trả 503/FAILED và vẫn giữ đăng ký. Hub đang dùng fallback log của TV2, chưa nghiệm thu LOG01 bền vững. Chưa tạo được bằng chứng hóa đơn Finance thật nên chưa gọi phần này là baseline SUCCESS đủ ba ứng dụng.

## 6. Sơ đồ và mở rộng sau baseline

![P2P ba ứng dụng — đối chiếu code, Finance còn chờ](../../docs/diagrams/arch_p2p_3app.png)

![P2P bốn ứng dụng — thiết kế dự kiến sau EXTP, chưa triển khai](../../docs/diagrams/arch_p2p_4app_design.png)

Nguồn Mermaid, SVG/PNG và cách dựng lại ở [docs/diagrams](../../docs/diagrams/README.md). Hai quan hệ baseline là Academic→LMS và Academic→Finance; sau mở rộng dự kiến thêm Academic→Notification. Caller→Academic và response không làm tăng số quan hệ chuyển tiếp nội bộ này.

Trước EXTP cần Finance thật, E2EP đủ ba app đạt và snapshot baseline đã lưu. Sau đó mới thêm adapter Notification vào P2P và ghi diff tệp/hàm/config thật; không dựng sẵn adapter rồi dùng cờ để thay bằng chứng mở rộng. Sơ đồ bốn app hiện là thiết kế, chưa phải minh chứng TC-03.

## 7. Các điểm TV2/TV3 cần đồng bộ khi ghép

- Notification là bước mở rộng bắt buộc của bài tập; chỉ OPT01/đo latency là bổ sung. Đề cương DOC01 hiện có chữ “tùy chọn” cạnh Notification, cần chủ tài liệu sửa khi review.
- So sánh số quan hệ phải tách mô hình một nguồn (P2P N−1, Hub N) khỏi mạng đủ cặp N(N−1)/2; không nói Hub luôn có ít quan hệ hơn demo P2P.
- P2P cũng phụ thuộc nguồn Academic; không diễn giải “không có Hub” thành “không có SPOF”.
- Khi tổng hợp timeout, đích sau mở rộng là tối đa ba đích; bốn ứng dụng nghiệp vụ bao gồm Academic. Không nhân 2 giây với bốn đích hoặc gọi timeout thư viện là giới hạn tuyệt đối toàn giao dịch.
- Chưa điền phần diff mở rộng/số liệu Finance vào chương kết quả trước khi có evidence tương ứng.
