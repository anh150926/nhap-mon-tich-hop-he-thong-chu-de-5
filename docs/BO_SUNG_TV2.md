# Bàn giao việc cần bổ sung cho TV2

> Hồ sơ lịch sử đến 03/12. Trạng thái hiện hành ngày 04/12: CMP01 đã review đạt; 10/12 việc TV1 và 7/9 review đã xong. Hạn 08/12 theo thông báo TV1; TV1 tự nộp. Xem [TV1 hiện tại](TV1_DEN_0812.md) và [đầu vào còn chờ](BAN_GIAO_CHO_TV2_TV3.md). Các số liệu/quyết định bên dưới giữ theo thời điểm ghi nhận.

> Cập nhật đồng bộ 03/12: [PR #22](https://github.com/anh150926/nhap-mon-tich-hop-he-thong-chu-de-5/pull/22) đã đưa EXTH/Notification qua Hub vào develop. TV1 review kỹ thuật đạt: 184 test trên nhánh, smoke Hub4 1/1 và 232 test trên bản ghép với phần TV1. Các đoạn có ngày/lượt chạy trước bên dưới được giữ làm lịch sử; EXTH không còn là đầu vào thiếu. CMP01, FAILH, báo cáo cuối và kiểm tra toàn nhóm vẫn cần hoàn thiện. [Bằng chứng](../evidence/github_sync_20261203/run.json).

> **Hồ sơ lịch sử 01/12.** Trạng thái hiện hành ở [hướng dẫn hiện tại](HUONG_DAN_BAT_DAU.md) và [quyết định chốt](CHOT_KY_THUAT_TV1.md). Finding, số test, nhánh và yêu cầu review cũ bên dưới chỉ mô tả thời điểm ghi nhận; không dùng lại làm việc đang chờ. Các nhiệm vụ chưa hoàn thành tiếp tục theo kế hoạch.

**Cập nhật sau bàn giao:** xem [review TV1 mới](REVIEW_TV1_MOC_0312.md). Nội dung bên dưới giữ lịch sử yêu cầu đầu tiên: bốn lỗi Hub/LMS đã sửa; Finance/Notification/logger và runner ban đầu đã có. Các điểm RUN01/E2E00/DUP01/DOC01 còn thiếu được ghi trong review mới, không suy từ checkbox cũ.

Rà soát ngày 01/12/2026 trên các commit LMS/Hub đã merge vào develop e6dbcbd và working tree TV1. Không đổi phạm vi phân công hoặc giờ; các mục dưới là hoàn thiện LMS01/HUB01/MAP01/E2EH/ENV01 hiện có. Chưa sửa source Hub/LMS trong lần rà soát này.

## 1. Những phần đã có

LMS có POST/GET/health, SQLite riêng và xử lý nhận lặp tuần tự. Hub có API, hai mapper, route LMS/Finance và tổng hợp lỗi riêng từng lời gọi. Mapping canonical→LMS/Finance đã khớp adapter P2P qua test cả ba học phần. Đây là nền tảng đã có; các lỗi dưới cần xử lý trước khi chốt nghiệm thu.

## 2. Hub báo SUCCESS dù ACK không đúng — ưu tiên trước baseline

**Tệp:** hub/router.py, nhánh xử lý HTTP 2xx trong route_registration_event. Probe dùng HTTP MockTransport trả 201 với `{"ok":true}` cho cả hai đích; Hub vẫn tổng hợp SUCCESS. Bằng chứng nằm trong [member_findings.json](../evidence/integration_review_20261201/member_findings.json), mục hub_accepts_wrong_ack. Đây là tái hiện với transport giả để kiểm tra router, không phải E2E thật.

**Cần làm:** sau 2xx, đọc JSON object và kiểm tra event_id/registration_id khớp request, ID kết quả không rỗng, status nghiệp vụ đúng (LMS ENROLLED, Finance CREATED; Notification SIMULATED khi bước mở rộng được phép). ACK sai/HTML/JSON khác kiểu phải là FAILED/INVALID_RESPONSE và giữ http_status thật. Không tính tiền trong validator Hub, chỉ kiểm tra receipt theo contract. Đích khác vẫn phải được thử gửi.

**Ca kiểm tra cần thêm:** đúng ACK mới/lặp; 2xx thiếu ID; ID sai; status sai; JSON không phải object; response không JSON; 4xx/5xx; timeout và mất kết nối. Trường hợp lỗi toàn đích trả 502/FAILED; lỗi một đích trả 200/PARTIAL. P2P đã kiểm tra ACK cơ bản, nên Hub cần cùng nguyên tắc để phép so sánh công bằng.

## 3. Validation Hub còn nhận credits=true và thiếu recipient

**Tệp:** hub/app.py, EventPayload. credits hiện bị Pydantic đổi true thành 1; notification_recipient có mặc định None. Probe API với dispatcher mock cho thấy cả hai request không hợp lệ vẫn 200 và dispatch được gọi.

**Cần làm:** credits là int strict >0, từ chối bool/chuỗi/số thực. notification_recipient là chuỗi bắt buộc không rỗng từ baseline như canonical contract. Giữ quy tắc string strip/không rỗng cho tên, mã và kỳ. Chốt cách xử lý trường thừa ở API01; không import DTO Academic để thay schema riêng của Hub.

**Nghiệm thu:** từng ca sai trả 422/VALIDATION_ERROR trước khi gọi router/HTTP/logger đích; payload đúng trong data/examples/academic_event.json vẫn được nhận. event_type không hỗ trợ vẫn 422, không có lời gọi đích.

## 4. LMS nhận trùng đồng thời còn lỗi repository

**Tệp:** services/lms/repository.py, create_or_get_enrollment. Ràng buộc UNIQUE đã có, nhưng chuỗi SELECT→SELECT→INSERT chưa được bảo vệ như một thao tác nguyên tử và chưa xử lý IntegrityError. Probe 32 lần gọi cùng payload bằng 16 thread quan sát được lỗi IntegrityError và có lần trả conflict sai cho cùng event/cùng nội dung; số lượng từng kết quả có thể thay đổi theo lần chạy.

**Cần làm theo thứ tự:**

1. Mở connection riêng cho mỗi lần gọi và đóng connection rõ ràng trong finally/contextlib.closing; `with conn` chỉ commit/rollback, không đóng connection. [Tài liệu Python sqlite3](https://docs.python.org/3.12/library/sqlite3.html#how-to-use-the-connection-context-manager).
2. Bao tra ID/so payload và insert trong transaction phù hợp (ví dụ BEGIN IMMEDIATE), hoặc bắt xung đột unique rồi đọc lại và phân loại đúng. Không chỉ bắt exception rồi trả 200 vô điều kiện.
3. Cùng event và cùng nội dung → duplicate, trả bản ghi cũ. Cùng event khác nội dung hoặc registration_id thuộc event khác → conflict. Giữ đúng cả hai ràng buộc.
4. Thêm test đồng thời: 32 request bằng nhau phải có một bản ghi, một created và các duplicate còn lại; không có 500/IntegrityError hoặc conflict giả. Test kết thúc phải giải phóng DB trên Windows, không cần GC để đóng connection.

Có thể chạy lại script audit bằng lệnh dưới. Đây là công cụ ghi finding, exit 0 chỉ có nghĩa đã ghi báo cáo; xem unresolved_findings, không dùng nó thay pytest pass:

```powershell
./.venv/Scripts/python.exe docs/review/probe_integration_gaps.py
```

## 5. Routing/logger cần chốt để ghép TV3

- Giữ hai route baseline bắt buộc, target không trùng; báo rõ cấu hình không hợp lệ thay vì im lặng bỏ Finance rồi báo SUCCESS với tập đích thiếu. Client Academic không hard-code danh sách route để bắt lỗi hộ Hub.
- Interface LOG01 giữ record_delivery(event_id,target,status,http_status,error,duration_ms) và list_deliveries(event_id=None). Sau khi TV3 có logger thật, xác nhận route gọi đúng interface, GET /logs lọc đúng, và log sống qua restart.
- Lỗi ghi log phải có stderr/giới hạn quan sát rõ ràng, không làm bỏ gửi đích khác; kiểm tra cả đường đọc log lỗi. Fallback memory hiện có chỉ phục vụ phát triển, không nghiệm thu LOG01.
- Chỉ sau baseline E2EH đạt/snapshot đã lưu mới bổ sung mapper/route Notification. ENABLE_NOTIFICATION phải được Hub dùng chọn route, không yêu cầu đổi cờ hoặc danh sách đích tại Academic.

## 6. Những thứ cần bàn giao trong PR

- [ ] Source LMS/Hub sửa các finding ở trên và unit test tương ứng.
- [ ] Log pytest cho LMS, mapper, router và API; phân biệt mock với HTTP thật.
- [ ] README module cập nhật lệnh start, env, đường dẫn DB/log và response mẫu thật; README LMS hiện vẫn còn mô tả create_app chưa cài.
- [ ] Collection Hub có request/assertion, không chỉ folder/variable rỗng; E2EH/FAILH sau khi đủ đầu vào.
- [ ] Ghi rõ phiên bản đã chạy trong ENV01; cảnh báo deprecation hiện có cần được đánh giá khi pin, không tự đổi dependencies chung để làm test khác vỡ.
- [ ] Review CFG01/ACA01/CLI01/REP01 của TV1; MAP01 của TV2 do TV3 review, LMS01/HUB01 do TV1 review theo kế hoạch.

Gói request/ACK và lệnh nạp cùng profile xem [hướng dẫn ghép nối](HUONG_DAN_GHEP_NOI.md). Không cần đợi Finance để sửa validation, ACK validator hoặc race của LMS; Finance thật chỉ cần khi nghiệm thu luồng đủ ba app.
