# Phân tích slide và định hướng báo cáo tổng nhóm 16

Ngày đối chiếu: 05/12/2026. Đầu vào mới của TV1: giảng viên đã yêu cầu nộp báo cáo tổng của nhóm; không làm báo cáo cá nhân trong lượt này. Hạn mới do TV1 xác nhận cùng ảnh Google Form là **20h00 ngày 07/12/2026, giờ Việt Nam**; không có giới hạn trang trong ảnh. Yêu cầu biên tập bổ sung: văn phong sinh viên nghiên cứu, khách quan, hạn chế đại từ ngôi thứ nhất; lý thuyết phục vụ việc giải thích thiết kế và sản phẩm đã thực hiện. Hướng dẫn nộp được cập nhật riêng, không ghi nhận đã gửi biểu mẫu.

## Tài liệu đã đối chiếu

Năm tập slide gốc có tổng cộng 270 trang PDF: Tiết 1 có 29, Tiết 2 có 79, Tiết 3 có 41, Tiết 4 có 74, Tiết 5 có 47. Tài liệu bổ trợ System Integration and Architecture có 86 trang. Số trang sau đây là **vị trí trang PDF**, vì Tiết 2 có trang ghi chú khiến số in trên slide lệch vị trí PDF. Bản trích xuất lại và SHA-256 nguồn được lưu riêng ở tmp/bao_cao_tong_20261205/slide_manifest.json ngoài source repo.

| Nguồn | Trọng tâm và vị trí | Cách vận dụng vào báo cáo |
|---|---|---|
| Tiết 1 | Trang 12–19: độc lập chức năng, liên hệ dữ liệu/quy trình, connection và integration | Chương 1 xác định vấn đề nghiệp vụ; Chương 5 đánh giá dữ liệu thực chứ không chỉ HTTP 200 |
| Tiết 2 | Trang 25–34: silo, EAI, Connect–Coordinate–Consistent | Phân biệt mục tiêu với cơ chế; nhận diện PARTIAL là trạng thái chưa nhất quán đầy đủ |
| Tiết 2 | Trang 35–54: P2P, Hub, ESB, API, EDA, lựa chọn theo nhu cầu | Chương 2 so sánh có điều kiện; không viết Hub luôn tốt hơn hay là ESB đầy đủ |
| Tiết 2 | Trang 61–79: availability, complexity, coupling/change, cost/lock-in, organization; dọc/ngang | Nhận xét phạm vi bảo trì và điểm phụ thuộc của sản phẩm; phân biệt cấu trúc kết nối với ranh giới nghiệp vụ |
| Tiết 3 | Trang 6–10, 12–33: What/Why/How/What if; vòng đời yêu cầu đến đánh giá | Chương 1 trình bày câu hỏi nghiên cứu và phương pháp; Chương 3 biến yêu cầu thành điều kiện kiểm chứng |
| Tiết 3 | Trang 30–35: go-live và success; tải, near real-time và lỗi | Không biến 282 test thành chứng minh tải 5.000 sinh viên; tách yêu cầu ví dụ trên lớp khỏi kết quả demo |
| Tiết 4 | Trang 7–25: information, transformation, coupling/cohesion, replication/federation/interface | Chương 2 giải thích tích hợp ngữ nghĩa, quyền sở hữu dữ liệu và adapter |
| Tiết 4 | Trang 26–53: process, service, portal | Định vị demo ở API và phối hợp quy trình đơn giản; không nhận đã có portal, BPM engine hay toàn bộ hệ thống trường |
| Tiết 4 | Trang 56–74: star/spaghetti, các mức EAI | Không đánh đồng hình ngôi sao của một nguồn P2P với việc đã có Hub; xác định integration point qua API |
| Tiết 5 | Trang 4–18: middleware, đồng bộ/bất đồng bộ | Hub hiện thực là HTTP đồng bộ; chưa có hàng đợi, temporal decoupling hay durable delivery |
| Tiết 5 | Trang 19–38: mô hình giao tiếp, MOM/RPC/transaction/integration server | So sánh vai trò, tránh nhầm topology P2P với Point-to-Point Channel của messaging |
| Tiết 5 | Trang 39–45: bốn phong cách tích hợp và bài toán chọn cách | Chương 2 phân tích file, DB chung, API và messaging theo tình huống đăng ký học phần |

## Kết luận về yêu cầu học thuật

Slide đề cao giải thích yêu cầu, luồng nghiệp vụ, ý nghĩa dữ liệu, lựa chọn kiến trúc, lỗi và đánh giá. Vì vậy báo cáo cần liên kết cơ sở lý thuyết với thiết kế, phần triển khai và kết quả thử nghiệm. Tuy nhiên, slide không xác nhận tỷ lệ chấm lý thuyết, số trang bắt buộc hoặc cho phép bỏ demo của chủ đề 05. Không biến dự đoán của TV1 thành quy định của giảng viên.

Bản mới là báo cáo chung có sáu chương, dùng giọng văn thống nhất. Bỏ chỉ dẫn giao việc TV1/TV2/TV3, nhãn dự thảo ở nội dung đọc chính và lịch sử PR khỏi bài nộp. Giữ trung thực giới hạn kỹ thuật, nguồn gốc từng lượt chạy và việc chưa có bằng chứng ba thành viên tự chạy. Không xác nhận thay chữ ký/review của người khác.

## Bố cục và dung lượng dự kiến

Bản rà soát mới rút gọn Chương 2 thành cơ sở phục vụ thiết kế và tăng nội dung sản phẩm ở Chương 1, 4, 5. Không áp tỷ lệ lý thuyết/thực hành cố định. Dung lượng được chốt theo bản Word/PDF sau khi kiểm tra dàn trang, bao gồm bìa, mục lục, tài liệu tham khảo và phụ lục; đây là lựa chọn biên tập, không phải yêu cầu số trang của học phần.

1. Bài toán và phương pháp: lý do, yêu cầu, câu hỏi nghiên cứu, phạm vi.
2. Cơ sở lý thuyết: EAI, các mức/phong cách, middleware, P2P/Hub, đồ thị kết nối, coupling/cohesion, canonical model, đồng bộ/bất đồng bộ, tin cậy và tiêu chí lựa chọn.
3. Thiết kế chung: trách nhiệm, dữ liệu, API, trạng thái, mapping, quyền sở hữu.
4. Triển khai: thành phần mã đã xây dựng, hai cấu hình nền, hai bản mở rộng, luồng thành công/ngoại lệ, một giao dịch thực tế đầy đủ và các vấn đề đã xử lý.
5. Kết quả và thảo luận: nguồn bằng chứng, đối soát, số kết nối, phạm vi thay đổi, SPOF/PARTIAL, giới hạn và ma trận lựa chọn.
6. Kết luận và hướng phát triển: trả lời câu hỏi nghiên cứu, điều kiện áp dụng, ưu tiên cải tiến.

Định dạng theo report/QUY_CACH_BAO_CAO.md: Times New Roman 13, chương 16, mục 14, tiểu mục 13, chữ đen, bảng nền trắng; A4, trái 2,5 cm, phải 2 cm, trên/dưới 2 cm, giãn dòng 1,3. Giữ tài sản bìa PTIT/RIPT có sẵn. Sử dụng đúng họ tên và mã sinh viên TV1 đã cung cấp.

## Những lỗi nội dung phải phòng tránh

- Công thức N(N−1)/2 thuộc mô hình đủ cặp, còn demo một nguồn có N−1 cạnh; Hub có N cạnh. Tăng bậc hai không phải cấp số nhân.
- Một POST và response không phải hai quan hệ; không gọi số request là số kết nối TCP.
- Hub giảm phụ thuộc địa chỉ/schema ở nguồn nhưng HTTP vẫn phụ thuộc thời gian, contract và khả dụng Hub.
- Trang 9 Tiết 5 nêu hạn chế một kiểu middleware P2P; không suy thành mọi ứng dụng P2P đều không thể ánh xạ. Code Academic có mapper trực tiếp.
- Messaging có thể hỗ trợ tách thời gian khi được thiết kế lưu bền/xác nhận phù hợp; thêm broker đơn lẻ không tự có HA, exactly-once hoặc độ tin cậy tuyệt đối.
- Canonical event chưa đồng nghĩa canonical enterprise model hoàn chỉnh; Hub không được tính tiền thay Finance.
- SUCCESS/PARTIAL/FAILED là kết quả tích hợp; SIMULATED chưa phải email thực; HTTP 200 chưa bảo đảm đúng dữ liệu.
- SQLite lưu trên tệp có thể giữ dữ liệu qua restart; không lặp lại lỗi cũ “SQLite không có persistence”.
- 282 test ngày 05/12 đạt trong 178,96 giây thuộc lượt kiểm tra commit 798cc5e; không cộng các suite 237/280/282 cũ, không diễn giải thời gian suite thành benchmark.

Nguồn ngoài đã mở đối chiếu ngày 05/12: IBM EAI, Enterprise Integration Patterns (các phong cách, Canonical Data Model, Translator, Router, Broker, Idempotent Receiver), RFC 9110, Microsoft Retry/Circuit Breaker. Danh mục chuyên môn trong báo cáo đánh số thống nhất; AI được khai báo ngắn gọn ở phụ lục, không đưa vào nguồn học thuật.

## Kết quả biên soạn

Bản báo cáo tổng mới: report/BAO_CAO_TONG_NHOM16_CHUDE05.docx và .pdf; nguồn nội dung cùng tên .md. Bản rà soát có sáu chương, 7 hình, 23 bảng (kể cả danh mục chữ viết tắt), 22 nguồn tham khảo và ba trường mục lục/danh mục tự cập nhật. Bản cuối có 48 trang vật lý, gồm bìa, 5 trang đầu đánh số La Mã và 42 trang đánh số Ả Rập. Kết quả kiểm tra được ghi trong evidence/bao_cao_tong_20261205/report_validation.json.

Thông tin thành viên được TV1 cung cấp trong lượt này: Nguyễn Lê Anh — B24DCCC020; Nguyễn Quang Hoàng — B24DCCC127; Nguyễn Khánh Toàn — B24DCCC261. Phân công theo TV1/TV2/TV3 được ánh xạ sang họ tên tại phụ lục; không tự gán tỷ lệ đóng góp hoặc xác nhận ba máy đã chạy.

Các hình kiến trúc và sequence của bản tổng được dựng riêng bằng SVG có chữ Times New Roman, đen trắng, nhãn đủ đọc trên A4; giữ source và PNG ở report/images/group_*. Kiểm tra lại hai phần slide nhiều hình: Tiết 4 trang 3/17/34 và Tiết 5 trang 6/18/30. Lý thuyết được giữ ở mức giải thích lựa chọn HTTP, ánh xạ, định tuyến, phụ thuộc và kết quả từng phần. Các nội dung nâng cao chưa triển khai được rút gọn thành hướng phát triển.
