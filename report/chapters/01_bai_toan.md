# Chương 1. Bài toán, mục tiêu và phạm vi

> Phần TV1 đã chốt kỹ thuật ngày 02/12; không cần ký hình thức. Hub4/EXTH đã kiểm chứng sau PR #22; CMP01 đã được review qua bốn cấu hình ngày 03/12. Xem [quyết định](../../docs/CHOT_KY_THUAT_TV1.md).

Chủ trì: TV1 / REP01. Phần TV1 chốt kỹ thuật ngày 02/12 trước hạn 06/12; cập nhật đối chiếu ngày 04/12 sau khi CMP01 đã review đủ bốn cấu hình. Chương này xác định bài toán và phương pháp; không phải kết quả nghiệm thu toàn hệ thống.

## 1.1. Bối cảnh và bài toán

Một yêu cầu đăng ký học phần liên quan đến nhiều ứng dụng: Academic quản lý đăng ký, LMS ghi danh học tập, Finance tính học phí và Notification ghi nhận thông báo giả lập. Các ứng dụng có trách nhiệm và dữ liệu riêng. Nếu chúng không trao đổi được thông tin, một đăng ký hợp lệ tại Academic chưa đủ để chứng minh sinh viên đã được ghi danh hoặc có hóa đơn.

Bài tập sử dụng nghiệp vụ này để khảo sát hai cách tổ chức tích hợp: Academic gọi trực tiếp các đích trong Point-to-Point (P2P), hoặc gửi một sự kiện chuẩn đến Hub để Hub ánh xạ và chuyển tiếp trong Hub-and-Spoke. Hai cấu hình phải dùng cùng dữ liệu, quy tắc nghiệp vụ và chính sách lỗi để kết quả so sánh có ý nghĩa. Động lực kết nối những ứng dụng có định dạng và nền tảng khác nhau là một nội dung của EAI; tài liệu IBM mô tả vai trò của API và middleware trong việc này. [1]

## 1.2. Các thành phần và quyền sở hữu dữ liệu

| Thành phần | Cổng | Trách nhiệm | Dữ liệu thuộc thành phần |
|---|---:|---|---|
| Academic | 8001 | Kiểm tra SV/môn/kỳ, tạo đăng ký và sự kiện; chọn đường tích hợp | Catalog Academic, đăng ký, event gốc, trạng thái và deliveries |
| LMS | 8002 | Nhận schema ghi danh và chống tạo bản ghi lặp | Ghi danh học tập |
| Finance | 8003 | Tra đơn giá và tính số tiền; xử lý yêu cầu hóa đơn | Đơn giá, hóa đơn và khóa chống lặp |
| Notification | 8004 | Ghi nhận thông báo qua kênh mock | Thông báo giả lập |
| Hub | 8000 | Nhận event, mapping, routing, tổng hợp kết quả và ghi log | Nhật ký điều phối; không sở hữu công thức học phí |

Mỗi ứng dụng nghiệp vụ lưu SQLite riêng. Tích hợp sử dụng API, không đọc chéo cơ sở dữ liệu. Seed JSON là dữ liệu khởi tạo chung của demo; Academic chỉ nhập trường danh mục cần cho nghiệp vụ của mình. Danh mục kỳ học do Academic cấu hình, không suy ra từ đơn giá Finance. Số tín chỉ lấy từ catalog, không do caller tùy ý truyền vào POST đăng ký.

Notification là bước mở rộng thuộc yêu cầu bài tập. Cờ bật/tắt dùng để tách baseline ba ứng dụng và cấu hình mở rộng bốn ứng dụng, không biến việc mở rộng thành tính năng tùy chọn. Hub là thành phần tích hợp bổ sung, không được tính như một ứng dụng nghiệp vụ khi dùng biến N trong chương 2.

## 1.3. Luồng đăng ký và kết quả cần quan sát

Caller gửi student_id, course_code và semester đến Academic. Academic từ chối dữ liệu không hợp lệ trước khi phát sinh tích hợp; nếu hợp lệ, hệ thống tự sinh registration_id/event_id, lưu PENDING, rồi gửi theo kiến trúc được chọn. Một khóa SV/môn/kỳ chỉ tạo một đăng ký; yêu cầu trùng trả 409 và không gửi tích hợp lần nữa.

LMS nhận thông tin ghi danh. Finance nhận mã SV, học phần, tín chỉ và kỳ; Finance tự tra đơn giá và tính tiền. Sau bước mở rộng, Notification chỉ xác nhận đã ghi nhận yêu cầu đăng ký, không khẳng định hóa đơn đã thành công. Các ID được giữ để đối soát giữa ứng dụng.

| Kết quả tích hợp | Ý nghĩa nghiệp vụ | HTTP Academic theo contract |
|---|---|---:|
| SUCCESS | Các đích của luồng được thử và đều thành công | 201 |
| PARTIAL | Có đích thành công và có đích lỗi | 200 |
| FAILED | Tất cả đích lỗi hoặc lỗi tầng tích hợp | 502 |
| FAILED khi Hub không kết nối được/timeout | Chưa nhận được kết quả từ Hub | 503 |

PARTIAL không đồng nghĩa học phí đã được xử lý. Khi lỗi, đăng ký vẫn được giữ để quan sát trạng thái; không tự rollback các ứng dụng và không tự gửi bù sau khi dịch vụ được bật lại. Trạng thái PENDING cũng có thể còn lại nếu tiến trình dừng giữa hai bước lưu; phục hồi tự động nằm ngoài phạm vi tối thiểu.

## 1.4. Mục tiêu và câu hỏi so sánh

Nhóm đặt ra bốn câu hỏi: logic tích hợp nằm ở đâu; Academic phụ thuộc vào những địa chỉ/schema nào; cần thay đổi những tệp nào khi thêm Notification; và khi Finance/Hub dừng thì bản ghi còn ở đâu. Việc trả lời dựa trên code, diff trước/sau mở rộng, HTTP response, log theo event_id và dữ liệu truy vấn qua API.

Số quan hệ tích hợp được đếm theo mô hình và đối chiếu hiện thực. Thời gian chờ và số request nghiệp vụ được ghi riêng. Không suy ra kiến trúc nào nhanh hơn chỉ từ số mũi tên; không dùng kết quả unit test có mock thay bằng chứng các ứng dụng độc lập đã trao đổi dữ liệu thật.

## 1.5. Phạm vi thực hiện

Phạm vi gồm baseline Academic–LMS–Finance ở cả P2P và Hub, mở rộng Notification ở mỗi nhánh, kiểm tra dữ liệu sai/trùng, lỗi một phần và Hub ngừng, kèm sơ đồ, hướng dẫn chạy, báo cáo và evidence. Dữ liệu giả lập hiện có 5 sinh viên, 3 học phần và 6 dòng đơn giá cho hai kỳ. Email dùng miền .example; các mức học phí chỉ minh họa.

Nhóm chọn Python 3.12, FastAPI, HTTP đồng bộ, SQLite, pytest và Postman để triển khai. Không xây giao diện nghiệp vụ lớn, xác thực người dùng thật, hàng đợi, retry/replay tự động, giao dịch phân tán, HA hay sản phẩm thương mại. Đo latency là bổ sung OPT01 nếu còn thời gian; phần này độc lập điều kiện đạt phạm vi cơ sở.

## 1.6. Trạng thái bằng chứng và giới hạn hiện tại

Ngày 04/12/2026, suite local đạt 280 test và bảy ca HTTP đều đạt, gồm đủ bốn cấu hình, Finance dừng ở P2P4 và Hub/LMS dừng trong baseline Hub. Các receipt giữ request/response, dữ liệu và kiểm tra cleanup/đóng cổng; [hồ sơ kiểm chứng](../../evidence/deep_source_review_20261204/README.md). Newman 50/50 thuộc lượt ngày 02/12, không phải kết quả chạy lại ngày 04/12. Lượt kiểm tra trên một máy không thay M05 toàn nhóm.

![P2P ba ứng dụng đã kiểm chứng](../../docs/diagrams/arch_p2p_3app_verified.png)

![P2P bốn ứng dụng đã kiểm chứng](../../docs/diagrams/arch_p2p_4app_verified.png)

Hai sơ đồ dùng [nguồn ba app](../../docs/diagrams/arch_p2p_3app_verified.mmd) và [nguồn bốn app](../../docs/diagrams/arch_p2p_4app_verified.mmd), có hai/ba quan hệ trực tiếp từ Academic; caller không được đếm. Finance tự tính tiền; Notification chỉ lưu thông báo mock. Hình _design và hình Finance còn chờ ở giai đoạn trước được giữ làm lịch sử, không dùng làm hình kết quả hiện tại.

Nguồn P2P trước EXTP được giữ trong gói baseline 01/12; nguồn Hub trước EXTH được định danh ở commit 78716ca. [Đối chiếu baseline TV1](../../evidence/tv1_until_0612_20261202/baseline_compare.json) cho thấy cùng nghiệp vụ tạo dữ liệu ghi danh/hóa đơn tương đương; hai lượt có UUID riêng và được liên kết trong từng kiến trúc. Đây chưa thay CMP01 so sánh đủ bốn cấu hình.

Hub đã có route Notification và TC-04 bốn app sau PR #22. CMP01 đã đối soát và được review trên bốn cấu hình. TV2 đã bàn giao FAILH TC-05/07; hai ca Hub4 nằm trong lượt tích hợp ngày 04/12 đạt 282 test, không lỗi hoặc bỏ qua ([kết quả](../../evidence/git_sync_20261204/run.json)). Đây là một lượt kiểm chứng tích hợp, không thay cho từng thành viên tự chạy cross-check M05. Không có retry/replay tự động, rollback phân tán, HA hoặc bằng chứng benchmark.

## Tài liệu tham khảo

[1] IBM, *What is enterprise application integration?*, đối chiếu lại 02/12/2026: https://www.ibm.com/think/topics/enterprise-application-integration. Sử dụng cho bối cảnh EAI; các quy tắc đăng ký và phạm vi demo do nhóm xác định tại [API contract](../../docs/API_CONTRACT.md) và [phân tích yêu cầu](../../docs/PHAN_TICH_YEU_CAU_CHU_DE_5.md).

## Liên kết bằng chứng P2P đã thực hiện

Ngày 01/12/2026, TV1 đã lưu baseline ba app trước và bản mở rộng bốn app sau. TC-03 có ba kết quả thành công, thông báo mock đúng người nhận; TC-06 có Finance lỗi, LMS/Notification vẫn thành công và hóa đơn không tự xuất hiện sau khôi phục. Đây là dữ liệu P2P, chưa thay đối chiếu Hub/CMP01 hoặc review. [Nguồn trước](../../evidence/baseline_3app/p2p/20261201_tv1/run.json), [nguồn sau](../../evidence/p2p_extension/20261201_tv1/run.json), [bảng thay đổi](../../docs/P2P_VS_HUB_CHANGE_DIFF.md).

Hai quan hệ P2P trước mở rộng và ba quan hệ sau khớp mô hình một nguồn N−1. Không dùng số này làm kết quả thực nghiệm của mạng đủ cặp hoặc chứng minh Hub nhanh/chậm. Các giới hạn không rollback, không tự gửi bù và chưa kiểm chứng ba máy vẫn giữ nguyên.
