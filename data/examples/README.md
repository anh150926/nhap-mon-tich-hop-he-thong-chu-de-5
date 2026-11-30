# Ví dụ contract dùng khi ghép nối

Chủ trì: TV1/API01. Mọi JSON ở đây là dữ liệu minh họa, không phải kết quả thực nghiệm. Hai ID trong bộ mẫu được dùng xuyên suốt để đối chiếu mapping và ACK; khi chạy API thật Academic tự sinh ID mới.

| Tệp | HTTP/trạng thái minh họa |
|---|---|
| registration_request.json | POST /registrations |
| academic_event.json | POST /events/register |
| lms_request.json | POST /enrollments |
| finance_request.json | POST /invoices, không truyền giá/số tiền |
| lms_response_created.json | 201/ENROLLED; nhận lặp hợp lệ dùng 200 và bản ghi cũ |
| finance_response_created.json | 201/CREATED; giá/số tiền do Finance tính |
| hub_response_success.json | HTTP Hub 200; Academic của đăng ký mới trả 201 |
| hub_response_partial.json | HTTP Hub 200; Academic 200/PARTIAL |
| hub_response_failed.json | HTTP Hub 502; Academic 502/FAILED |

Các duration_ms=1 trong mẫu chỉ minh họa kiểu dữ liệu. Không lấy chúng làm số đo latency. Khi Hub không chạy, không dùng mẫu failed toàn đích này: Academic phải 503, deliveries chỉ chứa target=hub vì chưa quan sát lời gọi đích.

Test tự động `tests/test_handoff_contract.py` giữ mẫu tương thích với schema/mapper thực tế. Quy trình start và config xem [hướng dẫn ghép nối](../../docs/HUONG_DAN_GHEP_NOI.md).
