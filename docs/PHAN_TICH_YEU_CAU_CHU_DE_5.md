# Phân tích yêu cầu — Chủ đề 05

**Học phần:** Nhập môn Tích hợp Hệ thống (RIPT1305).

**Chủ đề:** So sánh Point-to-Point và Hub-and-Spoke trong EAI.

**Cơ sở:** hai ảnh đề/hướng dẫn ngày 25/11/2026 do người dùng cung cấp. Phần “nhóm lựa chọn” dưới đây là thiết kế đề xuất, không phải nguyên văn yêu cầu giảng viên.

## 1. Yêu cầu từ đề

1. Vận dụng tích hợp dữ liệu, tích hợp ứng dụng, middleware, kiến trúc và quy trình nghiệp vụ; ưu tiên mô hình nhỏ, chạy lại được, chứng minh đúng nguyên lý.
2. Giả lập Academic, LMS và Finance với một luồng đăng ký học phần. Chạy cùng luồng qua kết nối trực tiếp và qua Integration Hub đơn giản; không cần nền tảng EAI đầy đủ.
3. Mô phỏng thêm Notification và xác định thành phần thay đổi ở từng cách.
4. Trình bày EAI, hai kiến trúc, coupling, mở rộng, chi phí tích hợp, quản trị tập trung và điểm lỗi tập trung.
5. Có hai sơ đồ, demo trao đổi dữ liệu/thông điệp thực tế, bảng kết nối thực tế và phân tích số kết nối tăng theo số hệ thống; kiểm tra tác động khi Hub tạm ngừng.
6. Có ít nhất một tình huống lỗi/ngoại lệ được kiểm thử. Dữ liệu giả lập; mọi thành viên hiểu sơ đồ, luồng và cơ chế tích hợp của toàn bộ demo.
7. Nộp bốn nhóm sản phẩm: báo cáo; mã/config/dữ liệu giả lập; hướng dẫn cài/chạy lại; bằng chứng kiểm thử và nhận xét.
8. Được tham khảo AI nhưng nhóm tự kiểm tra, giải thích và điều chỉnh được giải pháp. Hướng dẫn khuyến khích nêu ngắn gọn công cụ hỗ trợ đã dùng.

Hai ảnh không xác nhận hạn nộp 08/12/2026, không bắt buộc FastAPI/SQLite/pytest, số sinh viên giả lập, GitHub PR hay benchmark latency. Các nội dung này phải tách khỏi yêu cầu gốc.

Cập nhật ngày 05/12: TV1 cung cấp ảnh Google Form và xác nhận hạn **20h00 ngày 07/12/2026 (giờ Việt Nam)**, thay lịch 08/12 thông báo trước đó. Biểu mẫu yêu cầu lớp, nhóm theo phân công, đại diện nhóm trưởng và báo cáo điện tử gồm Word/PDF, trình bày theo tiêu chuẩn khoa học. Phần tải lên ghi tối đa một tệp, 100 MB; mô tả cho phép nén Word/PDF nhưng bộ lọc hiển thị PDF hoặc document, nên cần chọn định dạng thực tế được biểu mẫu chấp nhận. Không suy ra yêu cầu báo cáo cá nhân hoặc giới hạn trang. Xem [hướng dẫn nộp báo cáo tổng](HUONG_DAN_NOP_BAO_CAO_TONG.md).

## 2. Nhóm lựa chọn

- Python 3.12 + FastAPI, HTTP/JSON đồng bộ, SQLite riêng cho từng tiến trình, Postman/pytest. Việc tách tiến trình/cổng/DB giúp chứng minh độc lập; không phải bộ công nghệ duy nhất được đề cho phép.
- Academic là nguồn duy nhất. P2P gọi LMS/Finance trực tiếp; Hub gọi các đích thay Academic. Không thêm kết nối Finance → LMS khi nghiệp vụ không cần.
- Finance sở hữu đơn giá và công thức học phí. Hub chỉ chuyển đổi payload, định tuyến và ghi nhật ký điều phối.
- Event ban đầu có đủ tên người học, người nhận thông báo và kỳ học để việc thêm Notification không bắt nguồn bổ sung dữ liệu chỉ vì đã thiếu từ đầu.
- Notification mô phỏng bằng DB/log, trạng thái `SIMULATED`; thông báo đã ghi nhận yêu cầu, không khẳng định mọi bước đã hoàn tất.
- Dữ liệu nhỏ: dự kiến 5 sinh viên/3 học phần và đơn giá giả lập. Không dùng dữ liệu cá nhân thật.
- Timeout 2 giây/đích, không tự retry POST, không replay tự động, không rollback phân tán. Mỗi đích được thử độc lập; ghi rõ giới hạn khôi phục trong báo cáo.
- Ngoài lỗi Hub theo đề, nhóm kiểm tra Finance dừng, dữ liệu sai và nhận lặp. Benchmark độ trễ là tùy chọn; không là điều kiện đạt đề.

Chi tiết payload và HTTP: [API_CONTRACT.md](API_CONTRACT.md). Chi tiết test: [TEST_MATRIX.md](TEST_MATRIX.md).

## 3. Thành phần dự kiến

| Thành phần | Cổng | API chính | Vai trò |
|---|---|---|---|
| Academic | 8001 | `POST /registrations`, `GET /registrations`, `GET /health` | Kiểm tra/lưu đăng ký, tạo event, tổng hợp trạng thái tích hợp |
| LMS | 8002 | `POST /enrollments`, `GET /enrollments`, `GET /health` | Nhận `learner_code`, `class_id`, `full_name`, `semester` |
| Finance | 8003 | `POST /invoices`, `GET /invoices`, `GET /health` | Nhận `payer_id`, `course_ref`, `credits`, `semester`; tự tính `amount` |
| Notification | 8004 | `POST /notify`, `GET /notifications`, `GET /health` | Nhận `recipient`, `channel`, `content`; lưu thông báo giả lập |
| Hub | 8000 | `POST /events/register`, `GET /logs`, `GET /health` | Nhận event chuẩn; mapper theo đích; kết quả/log theo `event_id` |

Tên khác nhau giữa các ứng dụng thể hiện schema không đồng nhất. Tên trường trong cùng một API phải thống nhất giữa contract, code, test và Postman. LMS dùng `full_name`; Notification dùng `content`.

## 4. Diễn giải lý thuyết có điều kiện

- **Coupling:** Hub giảm việc Academic phải biết endpoint/schema từng đích. Academic vẫn phụ thuộc contract và khả năng phản hồi của Hub; HTTP đồng bộ vẫn có phụ thuộc về thời điểm. P2P cũng có thể dùng adapter và hợp đồng ổn định để giảm phụ thuộc.
- **Mở rộng:** phân biệt số quan hệ tích hợp và năng lực xử lý. Hub tập trung quản lý nhưng cũng có thể là nút thắt tải.
- **Chi phí:** demo ghi nhận tệp/module/cấu hình phải thay và phạm vi công việc thực tế; không suy ra chi phí thương mại bằng tiền từ vài dòng code.
- **Quản trị:** demo có nhật ký Hub tập trung. P2P vẫn có thể tổng hợp trạng thái ở Academic; không khẳng định chỉ Hub mới quan sát được lỗi.
- **SPOF:** Hub đơn lẻ dừng làm gián đoạn luồng đi qua Hub. Các ứng dụng đích có thể vẫn sống và tiếp tục chức năng độc lập. HA/redundancy hay broker là hướng cải tiến cần thiết kế riêng; thêm một broker đơn lẻ không mặc nhiên loại bỏ SPOF.

Tài liệu tham khảo để nhóm đối chiếu khi viết báo cáo: [Enterprise Integration Patterns — Message Routing](https://www.enterpriseintegrationpatterns.com/patterns/messaging/MessageRoutingIntro.html), [IBM — Application Integration](https://www.ibm.com/think/topics/application-integration), [Microsoft — Retry pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/retry). Các nguồn này hỗ trợ lý thuyết, không thay bằng chứng demo của nhóm.

## 5. Đếm kết nối đúng phạm vi

`N` là số **ứng dụng nghiệp vụ**, không gồm Hub, Postman hoặc script kiểm tra. Bảng thực tế đếm quan hệ gọi có hướng đã triển khai; một lời gọi HTTP và phản hồi không đếm thành hai quan hệ.

| Demo | P2P: các quan hệ gọi | Hub: các quan hệ gọi |
|---|---|---|
| 3 app | Academic → LMS, Academic → Finance: **2** | Academic → Hub, Hub → LMS, Hub → Finance: **3** |
| 4 app | Thêm Academic → Notification: **3** | Thêm Hub → Notification: **4** |
| Một nguồn đến N−1 đích | **N−1**, tăng tuyến tính | **N**, tăng tuyến tính |

Với **mô hình lý thuyết đủ mọi cặp**, P2P có `N(N−1)/2` kênh không hướng, hoặc `N(N−1)` cung nếu đếm hai chiều riêng. Hub có `N` kênh ứng dụng–Hub, hoặc `2N` cung nếu cũng đếm hai chiều riêng. P2P đủ cặp tăng bậc hai, **không phải cấp số nhân**. Chỉ so các số dùng cùng quy ước đếm và ghi rõ khi chuyển từ demo có hướng sang mô hình kênh lý thuyết.

Kết luận demo: P2P một nguồn có ít quan hệ hơn Hub. Lợi ích Hub quan sát được nằm ở vị trí mapping/routing, quản trị và phạm vi thay đổi; demo này không chứng minh mọi P2P đều tăng bậc hai hoặc Hub luôn nhanh hơn.

Một đăng ký bình thường không retry có 2/3 request liên dịch vụ ở P2P ba/bốn app, 3/4 ở Hub. Không tính request Postman → Academic, health check, GET đối soát hay phản hồi. Nếu bổ sung retry thì đếm riêng số lần gửi; không gọi request là số kết nối TCP.

## 6. Trạng thái và lỗi một phần

Academic lưu đăng ký ở `PENDING` trước khi gửi. Tất cả đích bật thành công: `SUCCESS`; một phần thành công: `PARTIAL`; không đích nào thành công hoặc không tới được Hub: `FAILED`. Trạng thái này mô tả **tích hợp**, không tự xác nhận hoàn tất đăng ký/học phí theo quy trình thương mại.

Khi Finance lỗi, LMS và Notification vẫn được thử gọi trong cả hai kiến trúc. Dữ liệu đã lưu không tự rollback; response/log phản ánh đúng phần thành công. Khi Hub dừng, Academic vẫn có thể lưu yêu cầu rồi trả lỗi tích hợp; các đích không nhận sự kiện mới. Chỉ bật lại dịch vụ chưa có nghĩa đã gửi lại dữ liệu thiếu.

Mỗi đích chống lặp bằng mã định danh và ràng buộc unique. Cùng event/cùng payload trả bản ghi cũ; cùng event/khác payload trả xung đột. Không diễn giải là bảo đảm exactly-once cho toàn hệ thống.

## 7. Bằng chứng và điều kiện đạt

- Mỗi ca có cấu hình, dữ liệu đầu vào, response, log và dữ liệu trước/sau liên kết cùng ID; ảnh chỉ là một phần bằng chứng.
- Lưu baseline ba app **trước khi** viết thêm adapter Notification. Đối chiếu cả mã/cấu hình của phiên bản trước và sau; có thể dùng snapshot nếu chưa có commit phù hợp. Không tự tạo commit/tag trong lần chỉnh kế hoạch này.
- Nếu mở rộng Hub thực tế phải sửa Academic thì ghi đúng và giải thích nguyên nhân; không ép kết quả 0 dòng. Tách mã của dịch vụ Notification mới khỏi mã tích hợp phải sửa.
- Nghiệm thu cuối khi đủ yêu cầu đề và bốn nhóm sản phẩm; các đường dẫn/phiên bản/số liệu khớp nhau, người khác chạy lại được. Sản phẩm dự kiến không được ghi thành sản phẩm đã chạy đạt.

## 8. Tổ chức thực hiện không ép thứ tự giai đoạn

Ưu tiên P0/P1 là quyết định điều phối của nhóm, không thay phân loại yêu cầu đề. Các ứng dụng/client/mapper/logger có thể phát triển theo contract ở những nhánh độc lập; nghiệm thu E2E cần dịch vụ thật. Baseline được lưu riêng trong E2EP/E2EH trước khi mở rộng từng nhánh; M03 chỉ tổng hợp hai baseline. Mỗi nhánh có thể tiếp tục test lỗi khi đã sẵn sàng, không chờ mốc M04.

Kế hoạch tách đầu vào để bắt đầu và đầu vào để nghiệm thu; có thể chuẩn bị phần độc lập khi chờ đầu vào thật. Các thành viên phối hợp theo nhiệm vụ, người review, sản phẩm và ngày mục tiêu, không theo giờ làm. Báo cáo phụ thuộc/tiến độ chỉ tổng hợp kế hoạch, không phải kết quả thực nghiệm của hệ thống. Xem [điều phối](DIEU_PHOI_CONG_VIEC.md) và [phân tích phụ thuộc/tiến độ](../plan/SCHEDULE_ANALYSIS.md).
