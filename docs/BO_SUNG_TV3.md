# Bàn giao việc cần bổ sung cho TV3

> Hồ sơ lịch sử đến 03/12. Trạng thái hiện hành ngày 04/12: CMP01 đã review đạt; 10/12 việc TV1 và 7/9 review đã xong. Hạn 08/12 theo thông báo TV1; TV1 tự nộp. Xem [TV1 hiện tại](TV1_DEN_0812.md) và [đầu vào còn chờ](BAN_GIAO_CHO_TV2_TV3.md). Các số liệu/quyết định bên dưới giữ theo thời điểm ghi nhận.

> Cập nhật đồng bộ 03/12: [PR #22](https://github.com/anh150926/nhap-mon-tich-hop-he-thong-chu-de-5/pull/22) đã đưa EXTH/Notification qua Hub vào develop. TV1 review kỹ thuật đạt: 184 test trên nhánh, smoke Hub4 1/1 và 232 test trên bản ghép với phần TV1. Các đoạn có ngày/lượt chạy trước bên dưới được giữ làm lịch sử; EXTH không còn là đầu vào thiếu. CMP01, FAILH, báo cáo cuối và kiểm tra toàn nhóm vẫn cần hoàn thiện. [Bằng chứng](../evidence/github_sync_20261203/run.json).

> **Hồ sơ lịch sử 01/12.** Trạng thái hiện hành ở [hướng dẫn hiện tại](HUONG_DAN_BAT_DAU.md) và [quyết định chốt](CHOT_KY_THUAT_TV1.md). Finding, số test, nhánh và yêu cầu review cũ bên dưới chỉ mô tả thời điểm ghi nhận; không dùng lại làm việc đang chờ. Các nhiệm vụ chưa hoàn thành tiếp tục theo kế hoạch.

**Cập nhật sau bàn giao:** xem [review TV1 mới](REVIEW_TV1_MOC_0312.md). Nội dung bên dưới giữ lịch sử yêu cầu đầu tiên: bốn lỗi Hub/LMS đã sửa; Finance/Notification/logger và runner ban đầu đã có. Các điểm RUN01/E2E00/DUP01/DOC01 còn thiếu được ghi trong review mới, không suy từ checkbox cũ.

Rà soát ngày 01/12/2026. TV3 đã có seed/test_cases và bản thảo ma trận/đề cương, Postman environment/khung collection. Các mục sau hoàn thiện đúng FIN01/NOT01/LOG01/RUN01/E2E00/DUP01/CMP01/GUIDE01/REP03/FINAL01 đã phân công, không tạo thêm module ngoài đề.

## 1. Ưu tiên Finance để mở baseline cho cả hai nhánh

Các file services/finance/app.py, billing.py, repository.py và test_finance.py hiện còn khung. Đây là đầu vào đang thiếu để Academic→LMS/Finance có hóa đơn thật và đạt SUCCESS.

**API phải bàn giao:**

| API | Hành vi |
|---|---|
| GET /health | 200 với service=finance, kiểm tra readiness được |
| POST /invoices | Đọc payer_id/course_ref/credits/semester và hai ID; tạo hóa đơn hoặc trả bản ghi lặp |
| GET /invoices | items; lọc event_id và registration_id; đủ trường để đối soát nghiệp vụ/giá/số tiền |

**Nghiệp vụ và lưu dữ liệu:**

- Nhập tuition_rates từ seed vào catalog Finance riêng; ánh xạ course_code của seed sang course_ref trong request. Khóa đơn giá theo học phần/kỳ, không đọc DB Academic.
- credits và unit_price là số nguyên dương, từ chối bool/số thực/giá trị âm hoặc 0. Finance tự tính amount, trả currency=VND. Không nhận amount/unit_price tùy ý từ caller.
- Mã học phần/kỳ không có đơn giá → 422/PRICE_NOT_FOUND; dữ liệu sai → 422/VALIDATION_ERROR; không tạo hóa đơn ở các đường lỗi.
- event_id unique và registration_id được bảo vệ; cùng event/cùng nghiệp vụ → 200 và hóa đơn cũ, cùng event khác nội dung hoặc reg thuộc event khác → 409/EVENT_CONFLICT. Xử lý đồng thời nguyên tử, không chỉ SELECT trước INSERT.
- Lưu snapshot đơn giá/số tiền của hóa đơn. Khi replay hợp lệ, trả hóa đơn cũ, không tính lại theo bảng giá đã sửa. Xem lỗi concurrency của LMS trong [bàn giao TV2](BO_SUNG_TV2.md) để tránh lặp lại.
- Hỗ trợ FINANCE_DB_PATH, SEED_FILE và RUNTIME_DIR của [helper cấu hình](../common/Set-DemoProfile.ps1); đóng connection rõ ràng, giữ DB sau restart.

**Test tối thiểu:** 3×500000=1500000; 4×550000=2200000; thiếu đơn giá; credits bool/0/âm; duplicate/conflict; đồng thời; hai bộ lọc GET; restart; cùng event sau thay giá vẫn trả hóa đơn cũ. Dùng DB tạm riêng, không sửa seed dùng chung để làm test âm.

## 2. Logger thật để Hub có bằng chứng bền vững

hub/logger.py hiện raise NotImplementedError; Hub đang fallback vào list trong RAM. Cần cài đúng interface đang được Hub gọi, không đổi tên/tham số mà thiếu cập nhật các bên:

```text
record_delivery(event_id, target, status, http_status, error, duration_ms) -> None
list_deliveries(event_id=None) -> list[dict]
```

- Dùng SQLite riêng hub_logs.db, hỗ trợ HUB_LOG_DB_PATH; timestamp có timezone, duration_ms không âm.
- Mỗi lần thử gửi là một dòng log. Không UNIQUE event_id/target để ghi đè hoặc làm mất các lần thử hợp lệ sau này.
- list_deliveries trả đúng khóa như contract, lọc event_id đúng và sống qua restart. Không truy cập DB LMS/Finance.
- Có test ghi/đọc/lọc, nhiều lần thử cùng event, restart, null http_status và xử lý lỗi DB. Phối hợp TV2 kiểm tra lỗi ghi log không cản chuyển tiếp đích khác.

## 3. Runner, reset và fixture — chưa có phần thực thi

scripts/run_cluster.py, reset_demo.py và tests/conftest.py hiện chưa chạy cụm thật. common/Set-DemoProfile.ps1 của TV1 chỉ nạp env; nó không thay RUN01.

- Runner dùng cùng profile/env cho mọi subprocess; phát hiện cổng bận, start đúng module, đợi /health từng service, timeout có thông báo rõ, stop/cleanup tiến trình do runner tạo. Không kill hàng loạt python hoặc tiến trình không thuộc cụm.
- Truyền cả *_URL và *_BASE_URL, cùng RUNTIME_DIR/DEMO_DATA_DIR và DB path riêng như helper. Có thể dùng profile khác/base port khác cho hai cụm; DB/cổng/ID của các test tách nhau.
- Reset chỉ DB/log được phép của profile đã chọn sau khi xác minh đường dẫn và stop đúng cụm. Không xóa cả runtime, không đụng source/seed/evidence và không reset trong lúc test khác dùng DB.
- Fixture khởi tạo và teardown có phạm vi rõ; không start/reset khi import hoặc collection pytest. TV1 viết assertion P2P, TV2 viết assertion Hub, TV3 chỉ cung cấp khung chạy chung.
- Test mở rộng cần baseline/snapshot riêng trước khi sửa nhánh; runner không được dựng sẵn adapter/route Notification để thay bước EXTP/EXTH.

## 4. Notification service có thể làm độc lập, chưa thêm vào route/client

NOT01 cần app thật POST /notify, GET /notifications và /health, DB riêng, chỉ channel=mock. Cùng event/cùng recipient/channel/content trả 200 và bản ghi cũ; cùng event khác nội dung trả 409/EVENT_CONFLICT. Response có notification_id, hai ID và SIMULATED. Không gửi email/SMS thật, không cần hóa đơn để tạo nội dung “đã ghi nhận yêu cầu đăng ký”.

Service có thể bàn giao trước, nhưng TV1/TV2 chỉ nối nó vào kiến trúc sau baseline từng nhánh. Kiểm tra đầu vào, chống lặp, bộ lọc ID và restart; hỗ trợ NOTIFICATION_DB_PATH. Hướng dẫn start phải chỉ đúng app/factory sau khi cài.

## 5. Đối soát, tài liệu và phần đã bàn giao cần rà thêm

- CMP01 dùng GET API và hai ID, so dữ liệu đăng ký/ghi danh/hóa đơn/thông báo; không đọc chéo DB. Tách quan hệ tích hợp khỏi số request, health/GET quan sát.
- DUP01 phân biệt caller đăng ký trùng (Academic 409, không dispatch lại) với đích nhận lặp hợp lệ (200, không tăng bản ghi). Không yêu cầu Academic gửi lại bằng POST /registrations để test idempotency đích.
- Postman environment là cấu hình client, không tự đặt env server. Collection P2P đã có folder smoke của TV1; TV2 tự bổ sung collection Hub. Không ghi hai collection đã nghiệm thu đầy đủ chỉ vì folder smoke xanh.
- Chỉnh chữ Notification “tùy chọn” trong đề cương: đây là bước mở rộng bắt buộc, chỉ OPT01/latency là bổ sung. Sửa cách diễn đạt “P2P không có SPOF” thành không có SPOF Hub nhưng vẫn phụ thuộc Academic.
- Không dùng số đích bằng bốn khi tính ngân sách timeout: bốn app gồm Academic, còn ba đích. Phân biệt timeout thư viện với thời gian tối đa tuyệt đối toàn giao dịch.
- Danh sách invalid_registrations đang gộp “kỳ không hợp lệ/không có đơn giá”. Chốt tách hai ca: kỳ ngoài catalog bị Academic 422 trước dispatch; kỳ hợp lệ nhưng thiếu giá là lỗi Finance và có thể thành PARTIAL, không phải Academic validation.
- README/module mô tả lệnh và response đã chạy thật, ghi rõ phần TODO; chương 5–6 chỉ đưa số liệu có evidence. Ghép chương TV1/TV2 vào báo cáo tổng sau review, không ghi thiết kế bốn app là kết quả thực nghiệm.

## 6. Checklist PR cho TV3

- [ ] FIN01 app/billing/repository + unit test + log chạy độc lập; bàn giao trước để mở đường tích hợp.
- [ ] LOG01 logger bền vững, interface đã đối chiếu TV2, test restart/lọc log.
- [ ] RUN01/E2E00 start/stop/reset/fixture có điều kiện đường dẫn và cổng; lệnh tái lập được trên môi trường sạch.
- [ ] NOT01 service mock độc lập và test; chưa nối trước baseline.
- [ ] Seed/test_cases, ma trận, đề cương và README đã sửa các điểm lệch nêu trên.
- [ ] API01 của TV1 và MAP01 của TV2 được review theo cột kế hoạch; dữ liệu DAT01/Finance/runner/logger nhận reviewer đúng người trước khi đánh dấu xong.

Mẫu payload/ACK có sẵn ở data/examples, lệnh chạy hiện có tại [hướng dẫn ghép nối](HUONG_DAN_GHEP_NOI.md). Không cần chờ TV1 viết thêm nghiệp vụ để bắt đầu Finance, logger hoặc Notification độc lập.
