# Lời mở đầu

Trong quy trình đăng ký học phần, hệ thống đào tạo, hệ thống quản lý học tập và hệ thống tài chính cùng sử dụng thông tin về một đăng ký nhưng đảm nhiệm những chức năng khác nhau. Nếu thông tin chỉ được ghi nhận tại hệ thống đào tạo, sinh viên có thể chưa được ghi danh trên LMS hoặc chưa có hóa đơn học phí. Bài toán này được sử dụng trong học phần Nhập môn Tích hợp Hệ thống để làm rõ mối liên hệ giữa kết nối kỹ thuật, phối hợp nghiệp vụ và tính nhất quán dữ liệu.

Đề tài nghiên cứu hai cách tổ chức tích hợp Point-to-Point và Hub-and-Spoke thông qua việc xây dựng một mô hình đăng ký học phần. Phần thực hiện gồm các dịch vụ Academic, LMS, Finance, Notification giả lập và một Integration Hub. Cùng một bộ dữ liệu và hợp đồng nghiệp vụ được sử dụng để chạy hai kiến trúc ở cấu hình ba và bốn ứng dụng. Bên cạnh các ca thành công, quá trình thử nghiệm còn khảo sát lỗi Hub, lỗi Finance, đầu vào không hợp lệ và yêu cầu lặp.

Kết quả cho thấy cả hai cách tổ chức đều đáp ứng được luồng nghiệp vụ trong phạm vi thử nghiệm. P2P đặt phần ánh xạ và gọi đích tại Academic; Hub tập trung các công việc này ở lớp trung gian. Khi bổ sung Notification, sự khác biệt thể hiện ở vị trí phải sửa mã và nơi quản lý kết quả gửi. Các tình huống lỗi đồng thời cho thấy giới hạn của cơ chế HTTP đồng bộ và nhu cầu theo dõi trạng thái xử lý từng phần.

Báo cáo trình bày cơ sở lý thuyết cần thiết, thiết kế đã lựa chọn, các thành phần đã triển khai và kết quả kiểm chứng. Những nhận xét về ưu điểm, hạn chế được rút ra từ sự đối chiếu giữa kiến thức học phần với mã nguồn, phản hồi API và dữ liệu thực nghiệm. Đây là mô hình phục vụ học tập với dữ liệu giả lập; kết quả được xem xét trong phạm vi chức năng và điều kiện thử nghiệm đã nêu.

# Danh mục chữ viết tắt

| Ký hiệu | Diễn giải | Ý nghĩa trong báo cáo |
|---|---|---|
| ACK | Acknowledgement | Phản hồi xác nhận xử lý tại đích |
| API | Application Programming Interface | Hợp đồng giao tiếp của ứng dụng |
| EAI | Enterprise Application Integration | Tích hợp ứng dụng doanh nghiệp |
| EDA | Event Driven Architecture | Kiến trúc hướng sự kiện |
| EIP | Enterprise Integration Patterns | Hệ thống mẫu tích hợp ứng dụng |
| ESB | Enterprise Service Bus | Trục dịch vụ doanh nghiệp |
| HA | High Availability | Tính sẵn sàng cao |
| HTTP | Hypertext Transfer Protocol | Giao thức trao đổi trong mô hình |
| JSON | JavaScript Object Notation | Định dạng dữ liệu trao đổi |
| LMS | Learning Management System | Hệ thống quản lý học tập |
| MOM | Message Oriented Middleware | Phần mềm trung gian hướng thông điệp |
| P2P | Point-to-Point | Kết nối trực tiếp giữa ứng dụng |
| RPC | Remote Procedure Call | Gọi thủ tục từ xa |
| SOA | Service Oriented Architecture | Kiến trúc hướng dịch vụ |
| SPOF | Single Point of Failure | Điểm lỗi đơn |
| UUID | Universally Unique Identifier | Mã định danh dùng liên kết bản ghi |

# Chương 1 Tổng quan bài toán và mục tiêu thực hiện

## 1.1 Bài toán đăng ký học phần

Một lần đăng ký học phần liên quan đến nhiều hệ thống. Academic tiếp nhận yêu cầu và quản lý đăng ký; LMS sử dụng thông tin đó để ghi danh người học; Finance lập hóa đơn theo học phần và học kỳ. Khi bổ sung Notification, một thông báo giả lập được tạo để ghi nhận yêu cầu. Các ứng dụng có chức năng riêng nhưng cùng tham gia một quy trình nghiệp vụ.

Nếu thông tin giữa các hệ thống được chuyển bằng nhập lại hoặc tệp thủ công, dữ liệu có thể được cập nhật ở những thời điểm khác nhau. Việc tự động gửi thông tin giúp giảm các bước lặp, đồng thời đặt ra yêu cầu về định dạng dữ liệu, thứ tự xử lý và phản hồi khi có lỗi. Vì vậy, bài toán tích hợp cần được xem xét từ kết quả nghiệp vụ mong muốn rồi mới lựa chọn cách kết nối.

Slide Tiết 1 phân biệt khả năng kết nối với khả năng phối hợp giữa các ứng dụng. Tiết 2 tiếp tục xem xét ba khía cạnh: kết nối được, phối hợp đúng quy trình và duy trì thông tin nhất quán. Trong đề tài, ba khía cạnh này được kiểm tra bằng lời gọi HTTP, trạng thái xử lý và bản ghi tại từng dịch vụ. [1, trang PDF 12–19; 2, trang PDF 30–34]

## 1.2 Mục tiêu và câu hỏi nghiên cứu

Mục tiêu là xây dựng một ví dụ có thể chạy lại để tìm hiểu P2P và Hub-and-Spoke, qua đó nhận xét cách bố trí trách nhiệm tích hợp và tác động khi hệ thống thay đổi hoặc gặp lỗi. Nền tảng lý thuyết được sử dụng để giải thích những lựa chọn thiết kế và kết quả quan sát được.

Bốn câu hỏi được đặt ra cho quá trình thực hiện: phần ánh xạ và định tuyến nằm ở đâu trong mỗi kiến trúc; khi thêm Notification thì thành phần nào phải sửa; trạng thái và dữ liệu ra sao khi Hub hoặc Finance dừng; kết quả thử nghiệm hỗ trợ được những nhận xét nào về mở rộng và quản lý tích hợp. Cách đặt câu hỏi này bám vào nội dung yêu cầu, cơ chế giao tiếp và tình huống lỗi trong slide Tiết 3. [3, trang PDF 6–10, 33–35]

Hai kiến trúc được đối chiếu trên cùng nghiệp vụ. API tiếp nhận đăng ký, danh mục dữ liệu, công thức học phí và cách hiểu trạng thái được giữ thống nhất. Điểm thay đổi chính là đường đi của sự kiện: từ Academic đến từng đích ở P2P, hoặc từ Academic qua Hub rồi đến các đích.

## 1.3 Sản phẩm đã thực hiện

Phần thực hiện đã xây dựng các dịch vụ độc lập, hai đường tích hợp và công cụ kiểm tra kết quả. Mỗi dịch vụ chạy trên tiến trình và cổng riêng, có dữ liệu SQLite riêng và trao đổi qua API. Notification được bổ sung để khảo sát thay đổi từ ba lên bốn ứng dụng nghiệp vụ. [16]

| Nhóm sản phẩm | Nội dung đã triển khai | Vị trí trong mã nguồn |
|---|---|---|
| Hợp đồng và dữ liệu | API, trạng thái, lỗi, dữ liệu khởi tạo và ca đầu vào | docs/API_CONTRACT.md; data/ |
| Academic và P2P | Kiểm tra đăng ký, lưu yêu cầu, ánh xạ và gọi trực tiếp các đích | services/academic/ |
| Hub | Tiếp nhận sự kiện, ánh xạ, định tuyến và ghi nhật ký gửi | hub/ |
| Các dịch vụ đích | Ghi danh, tính phí/lập hóa đơn, thông báo giả lập | services/lms/; services/finance/; services/notification/ |
| Vận hành và đối soát | Chạy cụm, chọn cấu hình, reset dữ liệu, đọc kết quả qua API | scripts/; common/ |
| Kiểm thử và báo cáo | Kiểm thử chức năng/tích hợp, hồ sơ ca thử, sơ đồ và tài liệu | tests/; evidence/; report/ |

Bốn cấu hình đã được kiểm tra là P2P ba ứng dụng, Hub ba ứng dụng, P2P bốn ứng dụng và Hub bốn ứng dụng. Các ca lỗi khảo sát Hub ngừng, Finance ngừng, đầu vào sai và yêu cầu lặp. Lượt hồi quy ngày 05/12/2026 trên bản hợp nhất 798cc5e đạt 282 ca kiểm thử; kết quả và phạm vi được trình bày tại Chương 5. [17, 18]

## 1.4 Phạm vi và cách thực hiện

Mô hình sử dụng Python, FastAPI, HTTP/JSON đồng bộ và SQLite. Việc lựa chọn các công nghệ này tạo điều kiện tách dịch vụ, theo dõi dữ liệu và tự động hóa kiểm thử trong phạm vi bài tập. Quá trình thực hiện bắt đầu từ hợp đồng API, sau đó xây dựng dịch vụ, chạy cấu hình nền, bổ sung Notification và kiểm tra các tình huống lỗi.

Dữ liệu gồm năm sinh viên, ba học phần và đơn giá giả lập theo hai kỳ. Email dùng miền .example; Notification chỉ lưu kết quả SIMULATED. Nghiệp vụ được giới hạn ở ghi nhận đăng ký, tạo ghi danh, lập hóa đơn và ghi thông báo. Các chức năng như tiên quyết, sĩ số, thanh toán thực và hủy đăng ký nằm ngoài phạm vi triển khai.

Khi đối chiếu mở rộng, mã nguồn trước và sau được sử dụng để xác định thành phần thay đổi. Khi đối chiếu dữ liệu, event_id và registration_id liên kết yêu cầu với bản ghi ở từng ứng dụng. Khi khảo sát lỗi, việc kiểm tra bao gồm phản hồi API, trạng thái dịch vụ và dữ liệu trước/sau. Hồ sơ của từng lượt giữ thông tin thời gian và môi trường tương ứng.

## 1.5 Tiêu chí đánh giá

| Tiêu chí | Nội dung quan sát | Căn cứ đối chiếu |
|---|---|---|
| Kết quả nghiệp vụ | Đúng người học, học phần, học kỳ và học phí | API và bản ghi theo cùng ID |
| Quan hệ tích hợp | Các cạnh gọi nghiệp vụ thực tế | Sơ đồ, mã nguồn và nhật ký truy cập |
| Mức phụ thuộc | Địa chỉ và cấu trúc dữ liệu cần biết | Client, bộ ánh xạ và cấu hình |
| Khả năng mở rộng | Thành phần phải sửa khi thêm Notification | Mã nguồn và bản so sánh trước/sau |
| Hành vi khi lỗi | Kết quả tại nguồn và các đích | Phản hồi, nhật ký và dữ liệu trước/sau |
| Khả năng chạy lại | Các bước khởi động, kiểm tra và dọn dữ liệu | Hướng dẫn và hồ sơ thực nghiệm |

Các tiêu chí tập trung vào chức năng và cách tổ chức tích hợp. Số quan hệ phản ánh cấu trúc kết nối; phạm vi sửa mã phản ánh vị trí phải bảo trì trong bản triển khai. Hai chỉ tiêu này hỗ trợ nhận xét về thiết kế, còn hiệu năng tải lớn và chi phí bằng tiền cần những phương pháp đánh giá khác.

# Chương 2 Cơ sở lý thuyết phục vụ thiết kế

## 2.1 Tích hợp hệ thống và EAI

Tích hợp hệ thống giúp những thành phần độc lập trao đổi thông tin và phối hợp để thực hiện chức năng chung. Với phần mềm doanh nghiệp, các ứng dụng thường có lịch sử phát triển, nhiệm vụ và cách lưu dữ liệu khác nhau. Do đó, việc kết nối được qua mạng mới là điều kiện ban đầu; dữ liệu trao đổi còn cần đúng ý nghĩa và được sử dụng đúng trong quy trình. [1, trang PDF 13–19]

EAI là tích hợp ứng dụng doanh nghiệp, hướng đến kết nối các hệ thống khác nhau để chia sẻ thông tin và hỗ trợ phối hợp nghiệp vụ. Trong slide học phần, mục tiêu được xem xét qua kết nối, điều phối và nhất quán. IBM cũng đề cập việc giảm các kho dữ liệu tách biệt và hỗ trợ quy trình khi giải thích EAI. [2, trang PDF 30–34; 6]

Trong bài toán đăng ký học phần, kết nối thể hiện ở việc Academic gửi được yêu cầu; điều phối thể hiện ở các bước gọi LMS, Finance và Notification; nhất quán thể hiện ở việc các bản ghi liên quan phản ánh cùng người học, học phần, kỳ và ID. Một phản hồi health 200 cho biết dịch vụ đang đáp ứng kiểm tra sức khỏe, còn kết quả nghiệp vụ được xác minh qua các API dữ liệu.

Việc giữ dữ liệu riêng cho từng ứng dụng phù hợp với sự phân chia chức năng. Academic quản lý đăng ký, LMS quản lý ghi danh và Finance quản lý học phí. Tích hợp tạo cách trao đổi giữa các bên trong khi mỗi ứng dụng tiếp tục chịu trách nhiệm với dữ liệu và quy tắc của mình.

## 2.2 Các mức và phong cách tích hợp

Slide Tiết 4 trình bày các góc nhìn hướng thông tin, quy trình, dịch vụ và giao diện người dùng. Tích hợp hướng thông tin quan tâm đến dữ liệu được chia sẻ; tích hợp quy trình xem xét thứ tự và điều kiện xử lý; hướng dịch vụ đóng gói chức năng để sử dụng lại; hướng portal hợp nhất điểm truy cập của người dùng. Các góc nhìn có thể cùng xuất hiện trong một hệ thống. [4, trang PDF 7–53]

Mô hình của đề tài chủ yếu trao đổi qua giao diện ứng dụng. LMS và Finance nhận dữ liệu bằng API, sau đó thực hiện chức năng riêng. Việc gọi các đích và tổng hợp trạng thái là một hình thức phối hợp quy trình ở mức đơn giản. Phạm vi này phù hợp với mục tiêu thử nghiệm hai kiến trúc mà chưa cần một bộ máy quy trình hoặc cổng người dùng hoàn chỉnh.

EIP phân loại bốn phong cách tích hợp cơ bản là trao đổi tệp, cơ sở dữ liệu chung, gọi chức năng từ xa và messaging. Tiết 5 sử dụng cách phân loại này để thảo luận việc chọn cơ chế theo nhu cầu của nghiệp vụ. [5, trang PDF 39–45; 7]

| Phong cách | Đặc điểm chính | Liên hệ với bài toán |
|---|---|---|
| Trao đổi tệp | Xuất dữ liệu để ứng dụng khác đọc và xử lý | Có thể dùng cho đối soát hoặc danh sách cuối ngày |
| DB chung | Nhiều ứng dụng làm việc trên một cấu trúc dữ liệu chung | Cần phối hợp cấu trúc dữ liệu và quyền truy cập |
| Gọi qua API | Gửi yêu cầu và nhận kết quả xử lý từ ứng dụng khác | Được chọn cho mô hình đăng ký học phần |
| Messaging | Chuyển thông điệp qua hạ tầng trung gian | Có thể dùng khi cho phép xử lý chậm và cần lưu yêu cầu |

Trao đổi tệp phù hợp với xử lý theo lô nhưng cần quản lý thời điểm nhận, định dạng và tệp lặp. DB chung giúp giảm việc chuyển bản sao, đồng thời làm các ứng dụng phụ thuộc vào cách tổ chức dữ liệu chung. Gọi qua giao diện từ xa giữ việc xử lý tại ứng dụng sở hữu chức năng, nhưng bên gọi phải xử lý tình huống đích chậm hoặc không sẵn sàng. [19, 20, 21]

Messaging có thể tách thời điểm gửi và xử lý khi được thiết kế cơ chế lưu bền, xác nhận và nhận lặp phù hợp. Đây là một hướng phát triển cho bước thông báo hoặc gửi lại sau lỗi. Bản triển khai hiện tại sử dụng HTTP đồng bộ để quan sát trực tiếp đường đi và kết quả của từng lần gửi. [22]

## 2.3 Middleware và giao tiếp đồng bộ

Middleware là phần mềm trung gian hỗ trợ các ứng dụng giao tiếp hoặc phối hợp xử lý. Tùy mục đích, chức năng có thể gồm truyền dữ liệu, ánh xạ, định tuyến, quản lý giao dịch hoặc theo dõi. Slide phân biệt góc nhìn logic về thông tin và trách nhiệm với góc nhìn vật lý về công nghệ được sử dụng để triển khai. [5, trang PDF 4–12, 30–38]

Trong giao tiếp đồng bộ, bên gọi chờ kết quả từ bên được gọi. Trong giao tiếp bất đồng bộ, việc tiếp nhận yêu cầu và xử lý kết quả cuối có thể diễn ra ở các thời điểm khác nhau. Cả hai cách đều cần xác định rõ lúc nào yêu cầu được tiếp nhận và lúc nào nghiệp vụ hoàn tất. [5, trang PDF 13–18]

Mô hình của đề tài dùng HTTP đồng bộ ở cả P2P và Hub. Academic chờ các đích trong P2P hoặc chờ Hub ở cấu hình HUB; Hub tiếp tục chờ kết quả các đích. Vì vậy, việc thêm Hub thay đổi cách tổ chức tích hợp nhưng chưa tách được thời gian hoạt động giữa các bên. Cơ chế timeout được sử dụng để ghi nhận lỗi khi một lần gọi không đáp ứng theo cấu hình.

Một Hub HTTP đơn giản cũng khác nền tảng ESB hoặc broker đầy đủ. Hub trong bài tập cung cấp tiếp nhận sự kiện, ánh xạ, định tuyến và nhật ký; chưa có hàng đợi thông điệp hay cơ chế phát lại tự động. Sự phân biệt này giúp liên hệ đúng giữa khái niệm trong slide với chức năng thực tế đã xây dựng.

## 2.4 Kiến trúc Point to Point

P2P tổ chức kết nối trực tiếp giữa những ứng dụng có nhu cầu trao đổi. Với ít hệ thống và ít thay đổi, đường gọi trực tiếp dễ triển khai và theo dõi. Slide Tiết 2 nêu trường hợp hai ứng dụng ổn định là tình huống P2P có thể phù hợp. [2, trang PDF 37–38]

Trong đề tài, Academic biết địa chỉ LMS và Finance, tạo dữ liệu đúng cấu trúc của từng đích rồi gửi yêu cầu. Khi thêm Notification, phần tích hợp tại Academic có thêm phép ánh xạ và lời gọi mới. Như vậy, sự hiểu biết về các đích được đặt ở ứng dụng nguồn.

Khi nhiều ứng dụng cùng trao đổi trực tiếp, các phần chuyển đổi và cấu hình có thể phân tán ở nhiều nơi. Thay đổi một giao diện đích có thể kéo theo thay đổi tại những nguồn sử dụng nó. Mức độ ảnh hưởng phụ thuộc số quan hệ thật, độ ổn định của hợp đồng và cách tách bộ ánh xạ.

P2P vẫn có thể sử dụng bộ chuyển đổi dữ liệu và nhật ký rõ ràng. Trong mô hình, các hàm ánh xạ được triển khai ở client của Academic. Vì vậy, nội dung so sánh tập trung vào vị trí đặt và bảo trì logic tích hợp thay vì xem ánh xạ là chức năng chỉ Hub mới có. [5, trang PDF 8–9; 16]

## 2.5 Kiến trúc Hub and Spoke

Hub-and-Spoke sử dụng một thành phần tích hợp trung gian. Nguồn gửi sự kiện tới Hub; Hub xác định các đích, chuyển đổi dữ liệu phù hợp và gửi tiếp. Cách tổ chức này tập trung phần hiểu biết về kết nối đích và giảm việc từng nguồn phải giữ các phép chuyển đổi riêng. Ý tưởng tập trung kiểm soát luồng cũng được trình bày trong mẫu Message Broker của EIP. [11]

Trong mô hình, Academic gửi sự kiện COURSE_REGISTERED tới Hub. Hub tiếp nhận cùng một biểu diễn nguồn rồi tạo payload cho LMS, Finance và Notification. Khi Notification được thêm, thay đổi tập trung tại phần định tuyến và ánh xạ của Hub.

Việc giữ nguồn ổn định có điều kiện: sự kiện ban đầu đã chứa đủ dữ liệu phục vụ đích mới. Nếu một đích cần thông tin khác, nguồn hoặc hợp đồng trao đổi vẫn có thể phải thay đổi. Lợi ích của Hub được đánh giá qua trường hợp Notification đã triển khai và qua vị trí quản lý sự thay đổi đó.

Hub đồng thời trở thành một điểm phụ thuộc của đường tích hợp. Khi chỉ triển khai một Hub, việc Hub dừng có thể làm gián đoạn luồng dù các ứng dụng đích vẫn hoạt động. Đây là lý do đề tài kiểm tra riêng tình huống Hub ngừng và quan sát dữ liệu tại các dịch vụ còn lại.

## 2.6 Mức phụ thuộc và phân chia trách nhiệm

Coupling mô tả mức phụ thuộc khiến thay đổi ở một thành phần có thể ảnh hưởng thành phần khác. Cohesion mô tả mức tập trung của các chức năng bên trong một thành phần quanh trách nhiệm của nó. Hai khái niệm được sử dụng để nhận xét ranh giới giữa Academic, các đích và lớp tích hợp. [4, trang PDF 10–16]

| Chiều phụ thuộc | P2P đã triển khai | Hub đã triển khai |
|---|---|---|
| Địa chỉ | Academic biết URL từng đích | Academic biết Hub; Hub biết các đích |
| Cấu trúc dữ liệu đích | Bộ ánh xạ nằm tại Academic | Bộ ánh xạ đích nằm tại Hub |
| Ý nghĩa nghiệp vụ | Các bên thống nhất người, môn, kỳ và ID | Các bên vẫn thống nhất sự kiện và ý nghĩa trường |
| Thời gian | Academic chờ kết quả đích | Academic chờ Hub; Hub chờ đích |
| Phối hợp xử lý | Academic gửi và tổng hợp | Hub gửi và tổng hợp rồi trả về nguồn |

Hub chuyển một phần phụ thuộc từ Academic sang trung gian. Nguồn ít phải biết cấu trúc riêng của LMS và Finance, nhưng vẫn phụ thuộc hợp đồng phản hồi và khả năng đáp ứng của Hub. Vì vậy, giảm phụ thuộc cần được nêu theo từng khía cạnh cụ thể.

Về phân chia trách nhiệm, Academic quản lý đăng ký, LMS quản lý ghi danh và Finance tính học phí. Hub chỉ chuyển đổi và gửi dữ liệu, không tính tiền thay Finance. Việc giữ một nơi sở hữu công thức học phí giúp tránh hai thành phần áp dụng các quy tắc khác nhau.

## 2.7 Sự kiện chung và cơ chế chuyển đổi dữ liệu

Các hệ thống có thể dùng cùng JSON nhưng đặt tên và hiểu trường dữ liệu khác nhau. Trong mô hình, student_id ở Academic được chuyển thành learner_code tại LMS và payer_id tại Finance. Việc ánh xạ dựa trên sự tương ứng đã quy định trong hợp đồng, bao gồm cả tên trường và ý nghĩa người học, học phần, học kỳ.

Canonical Data Model cung cấp biểu diễn chung tại ranh giới tích hợp để hạn chế các phụ thuộc trực tiếp giữa định dạng riêng của ứng dụng. Đề tài vận dụng ý tưởng này ở mức một sự kiện đăng ký học phần. event_id và registration_id liên kết toàn bộ quá trình; phần payload chứa thông tin cần cho các đích đang xét. [8]

Message Translator đảm nhiệm chuyển đổi biểu diễn, còn Message Router lựa chọn nơi nhận. Trong mã nguồn Hub, các hàm chuyển đổi được tách khỏi phần đọc cấu hình và gửi yêu cầu. Cùng cách phân chia này được thể hiện ở client P2P, nhưng đặt tại Academic. [9, 10]

Sự kiện chung không thay quyền sở hữu dữ liệu của từng ứng dụng. Academic cung cấp số tín chỉ theo danh mục; Finance tra đơn giá riêng và tạo amount. Thiết kế này vừa tạo được luồng trao đổi thống nhất, vừa giữ quy tắc tính phí tại bên chịu trách nhiệm.

## 2.8 Cách đếm quan hệ tích hợp

Trong báo cáo, N là số ứng dụng nghiệp vụ, gồm Academic và các đích; Hub và công cụ kiểm thử được xét riêng. Một quan hệ tích hợp là một cạnh gọi nghiệp vụ. Yêu cầu và phản hồi của cùng một lời gọi thuộc cùng quan hệ.

Với mô hình lý thuyết mọi cặp ứng dụng đều cần trao đổi, số quan hệ P2P không phân biệt hướng là N(N−1)/2. Khi đếm hai chiều riêng, số cung là N(N−1). Tổng số quan hệ tăng bậc hai theo N. Đây là kết quả của giả định đủ mọi cặp.

Trong mô hình đã xây dựng, chỉ Academic phát sinh sự kiện đăng ký. P2P có N−1 cạnh từ Academic tới các đích. Hub có một cạnh Academic→Hub và N−1 cạnh Hub→đích, tổng cộng N cạnh. Do đó, hai cấu hình trong bài tập đều tăng tuyến tính khi thêm một đích.

| N ứng dụng | P2P một nguồn N−1 | Hub N | P2P đủ cặp N(N−1)/2 |
|---|---|---|---|
| 3 | 2 | 3 | 3 |
| 4 | 3 | 4 | 6 |
| 6 | 5 | 6 | 15 |
| 10 | 9 | 10 | 45 |

Hai hàng N=3 và N=4 tương ứng số ứng dụng của các cấu hình đã chạy; N=6 và N=10 là ví dụ tính theo công thức. Số liệu thực nghiệm được đối chiếu với mô hình một nguồn, còn công thức đủ cặp dùng để giải thích trường hợp tổng quát khác về nhu cầu trao đổi.

Số lần gửi HTTP cũng được tách khỏi số cạnh logic. Với một đăng ký thành công, mỗi cạnh được gửi một lần và không retry, hai số có cùng giá trị. Khi có gửi lại hoặc lỗi trước khi gửi, số yêu cầu có thể khác. Health check, GET đối soát và kết nối TCP không nằm trong phép đếm POST nghiệp vụ của báo cáo.

## 2.9 Trạng thái lỗi một phần và chống lặp

Khi một yêu cầu đi qua nhiều ứng dụng, các bước có thể không cùng thành công. Ví dụ LMS đã ghi danh nhưng Finance chưa tạo hóa đơn. Mô hình sử dụng PARTIAL để biểu diễn tình huống này, qua đó phân biệt kết quả tích hợp với việc chỉ tiếp nhận được yêu cầu.

Mỗi SQLite bảo vệ thao tác trong phạm vi ứng dụng của mình. Các lần ghi tại LMS và Finance không nằm trong cùng transaction với Academic. Vì vậy, dữ liệu đã ghi tại một đích vẫn tồn tại khi đích khác lỗi. Phạm vi triển khai lưu kết quả từng phần và chưa có thao tác rollback hoặc gửi bù tự động.

Idempotent Receiver là cách xử lý sao cho cùng một thông điệp nhận lại không tạo thêm tác động tương ứng. Trong đề tài, cùng event_id và cùng payload trả lại bản ghi cũ; dữ liệu xung đột theo ID bị từ chối. Tại Academic còn có quy tắc chặn đăng ký trùng theo sinh viên, học phần và kỳ. [12]

POST không tự có tính an toàn khi gửi lại chỉ vì được thực hiện qua HTTP. Quy tắc chống lặp cần được định nghĩa trong API và kiểm chứng bằng số bản ghi. Các kiểm tra hiện có xác nhận khả năng chống lặp cục bộ tại dịch vụ; cơ chế gửi lại và phục hồi xuyên nhiều ứng dụng là phần phát triển tiếp theo. [13, mục 9.2.2]

## 2.10 Cơ sở lựa chọn và hướng đánh giá

Lựa chọn kiến trúc cần dựa trên số hệ thống, nhu cầu thay đổi, cách phản hồi nghiệp vụ và khả năng vận hành. Với mô hình học tập, những yếu tố này được cụ thể hóa thành các phép đối chiếu có thể thực hiện bằng mã nguồn và ca thử. [2, trang PDF 51–66]

| Khía cạnh | Câu hỏi cần xem xét | Cách đánh giá trong đề tài |
|---|---|---|
| Thay đổi | Thêm đích thì sửa nơi nào | Mở rộng Notification ở hai kiến trúc |
| Khả dụng | Hub hoặc một đích dừng thì sao | Ca Hub dừng và Finance dừng |
| Quản lý kết quả | Có thể lần theo một đăng ký không | ID gốc, nhật ký và API đối soát |
| Bảo trì | Nơi nào giữ thông tin về từng đích | Bộ ánh xạ, cấu hình và client |

Chi phí tích hợp trong bài tập được thảo luận qua phạm vi công việc và trách nhiệm bảo trì. Chưa có dữ liệu để quy đổi thành chi phí nhân công, license hoặc hiệu quả tài chính. Khả năng mở rộng về số đích cũng được tách khỏi khả năng chịu tải, vốn cần một phép đo hiệu năng riêng.

Cơ sở lý thuyết trên được sử dụng để giải thích thiết kế và kết quả trong các chương tiếp theo. Phần thực nghiệm tập trung làm rõ những đánh đổi quan sát được trong mô hình đã xây dựng.

# Chương 3 Thiết kế mô hình và hợp đồng giao tiếp

## 3.1 Yêu cầu nghiệp vụ và điều kiện kiểm chứng

Academic tiếp nhận một yêu cầu đăng ký gồm student_id, course_code và semester. Người gọi không được tự khai đơn giá hoặc số tín chỉ để tác động kết quả tính phí. Academic kiểm tra danh mục của mình trước khi sinh ID và ghi yêu cầu. Mỗi bộ ba sinh viên, học phần và học kỳ chỉ có một đăng ký trong phạm vi mô hình. [16]

Sau khi tiếp nhận hợp lệ, mô hình phải gửi thông tin cho tất cả đích được bật. Một đích lỗi không ngăn thử các đích còn lại. Kết quả trả cho người gọi phải thể hiện được đích nào thành công, đích nào thất bại và trạng thái tích hợp tổng hợp. Nếu đầu vào sai hoặc đăng ký trùng, các đích không được tăng dữ liệu do yêu cầu đó.

| Yêu cầu | Điều kiện kiểm chứng | Nhóm ca liên quan |
|---|---|---|
| Đăng ký hợp lệ | ID gốc khớp bản ghi LMS và Finance | TC-01, TC-02 |
| Mở rộng thông báo | Có bản ghi SIMULATED đúng người nhận | TC-03, TC-04 |
| Hub ngừng | Nguồn trả FAILED; đích vẫn khỏe và không ghi mới | TC-05 |
| Finance lỗi | Đích còn lại vẫn xử lý; tổng hợp PARTIAL | TC-06, TC-07 |
| Nhận lặp | Trả bản ghi cũ, không tăng số dòng | TC-08 |
| Sai hoặc trùng đăng ký | Trả lỗi theo hợp đồng API, không phát thêm event | TC-09 |

Các điều kiện kiểm chứng được xác định trước khi chạy để liên kết yêu cầu với kết quả có thể quan sát. Chẳng hạn, ca Hub dừng được kiểm tra đồng thời qua phản hồi của Academic, tình trạng các đích và số bản ghi mới. Cách thực hiện này vận dụng vòng đời từ yêu cầu đến đánh giá trong Tiết 3. [3, trang PDF 12–33]

## 3.2 Ranh giới và quyền sở hữu của thành phần

| Thành phần | Trách nhiệm chính | Dữ liệu quản lý |
|---|---|---|
| Academic | Kiểm tra danh mục, lưu đăng ký, phát event, lưu kết quả | Sinh viên, học phần, kỳ, đăng ký |
| LMS | Tiếp nhận và bảo vệ quy tắc ghi danh | Bản ghi enrollments |
| Finance | Tra đơn giá, tính tiền, tạo hóa đơn | Đơn giá và invoices |
| Notification | Lưu yêu cầu thông báo giả lập | Bản ghi notifications |
| Integration Hub | Tiếp nhận sự kiện, ánh xạ, định tuyến và ghi nhật ký gửi | Nhật ký điều phối |

Academic quản lý sự kiện phát sinh đăng ký nhưng không sở hữu mọi quyết định phía sau. Finance tự tra đơn giá và tính amount. LMS quyết định kết quả ghi danh hợp lệ theo hợp đồng API. Hub không đọc chéo DB đích để sửa dữ liệu và không tính tiền thay Finance. Việc tách này giữ các chức năng của từng dịch vụ tập trung vào trách nhiệm riêng và giảm nhân bản quy tắc nghiệp vụ.

Các ứng dụng chạy trên tiến trình và cổng riêng. Sự độc lập này cho phép dừng một dịch vụ mà không cần dừng các dịch vụ còn lại. Dù chạy cùng một máy trong thực nghiệm, giao tiếp vẫn qua HTTP. Kết quả chứng minh sự tách biệt ở mức tiến trình/API, chưa chứng minh triển khai phân tán đa máy hoặc khả dụng cao.

## 3.3 Dữ liệu giả lập và mô hình lưu trữ

Dữ liệu khởi tạo gồm năm sinh viên SV001–SV005, ba học phần THHT01–THHT03 và đơn giá theo hai kỳ 2026-1, 2026-2. THHT01 và THHT02 có ba tín chỉ; THHT03 có bốn tín chỉ. Đơn giá mẫu là 500.000 hoặc 550.000 đồng mỗi tín chỉ tùy học phần, không đại diện mức học phí thật. [16, data/seed_data.json]

Một ví dụ xuyên suốt là SV001 đăng ký THHT01 trong kỳ 2026-1. Academic lấy số tín chỉ từ danh mục, gửi thông tin tới Finance qua đường tích hợp đã chọn. Finance tra đơn giá 500.000 đồng và tính amount = 3 × 500.000 = 1.500.000 đồng. Công thức giống nhau ở cả P2P và Hub, nhờ đó có thể dùng để kiểm tra tương đương nghiệp vụ.

Mỗi dịch vụ dùng một tệp SQLite riêng. Academic lưu danh mục và đăng ký; các đích lưu kết quả của mình; Hub lưu nhật ký. Tệp DB có thể giữ dữ liệu khi tiến trình khởi động lại nếu tiếp tục dùng đúng đường dẫn. Reset hoặc đổi thư mục dữ liệu chạy thử có thể tạo bộ dữ liệu khác, nên mọi lượt kiểm tra phải ghi rõ cấu hình chạy và thư mục dữ liệu.

Thiết kế không có ràng buộc khóa ngoại xuyên DB. Sự liên hệ giữa đăng ký, ghi danh và hóa đơn được kiểm tra bằng ID trao đổi qua API. Do đó, tính nhất quán xuyên ứng dụng là kết quả của quy trình tích hợp và đối soát, không phải tính chất tự có từ SQLite.

## 3.4 Định danh và sự kiện đăng ký

Academic sinh registration_id để xác định đăng ký và event_id để xác định sự kiện cần tích hợp. Hai ID được giữ nguyên qua các bộ ánh xạ và phản hồi để đối soát. LMS, Finance và Notification có thêm ID bản ghi riêng như enrollment_id hoặc invoice_id. Các ID riêng giúp tham chiếu dữ liệu cục bộ, còn hai ID gốc liên kết chúng với nghiệp vụ ban đầu.

Event COURSE_REGISTERED gồm danh tính sự kiện, đăng ký, người học, học phần, số tín chỉ, kỳ và người nhận thông báo. Nó mang đủ ngữ cảnh cho các đích hiện tại. Nguồn vẫn phải biết hợp đồng API của event; Hub không thể tự tạo ra thông tin nghiệp vụ chưa tồn tại trong event hoặc một nguồn dữ liệu được phép truy cập.

Tên COURSE_REGISTERED trong mô hình cho biết Academic đã ghi nhận đăng ký gốc. Nó không khẳng định mọi đích đã hoàn tất hoặc học phí đã thanh toán. Trạng thái tích hợp được quản lý riêng để tránh gán một ý nghĩa quá rộng cho tên sự kiện. Đây cũng là cơ sở để Notification dùng nội dung ghi nhận yêu cầu thay vì thông báo hoàn tất tài chính.

## 3.5 Hợp đồng API và phản hồi xác nhận

| API | Tác dụng | Kết quả hoặc lỗi chính |
|---|---|---|
| Academic POST /registrations | Tiếp nhận đăng ký | 201 SUCCESS; 200 PARTIAL; 422, 409, 502, 503 |
| LMS POST /enrollments | Tạo ghi danh | 201 mới; 200 lặp; 422 hoặc 409 |
| Finance POST /invoices | Tính phí và tạo hóa đơn | 201 mới; 200 lặp; 422 hoặc 409 |
| Notification POST /notify | Ghi thông báo giả lập | 201 mới; 200 lặp; 422 hoặc 409 |
| Hub POST /events/register | Nhận event và gọi đích | 200 SUCCESS/PARTIAL; 422 hoặc 502 |

Mã HTTP cần được đọc trong ngữ cảnh hợp đồng API. Academic dùng 201 khi đăng ký và các bước tích hợp thành công, 200 khi kết quả một phần, 502 khi mọi đích thất bại và 503 khi không tới được Hub. Một mã 200 ở đây vẫn có thể mang integration_status=PARTIAL. Phản hồi chứa deliveries để người đọc thấy kết quả chi tiết thay vì suy từ mã HTTP duy nhất. [16, docs/API_CONTRACT.md]

Một ACK thành công phải khớp event_id và registration_id, có ID bản ghi không rỗng và đúng trạng thái nghiệp vụ của đích. Nếu đích trả 2xx nhưng body sai, client đánh dấu INVALID_RESPONSE thay vì tính thành công. Quy tắc này bảo vệ trường hợp endpoint có phản hồi nhưng phản ánh nhầm sự kiện hoặc thiếu dữ liệu cần thiết.

Các endpoint GET phục vụ quan sát gồm /registrations, /enrollments, /invoices và /notifications, với bộ lọc ID phù hợp. Hub cung cấp /logs?event_id=... để xem lần gửi. /health thể hiện trạng thái tiến trình. Các API đọc này không tạo thêm bản ghi và được tách khỏi luồng POST nghiệp vụ khi đếm yêu cầu.

## 3.6 Ánh xạ dữ liệu tới từng ứng dụng

| Event nguồn | Payload LMS | Payload Finance | Payload Notification |
|---|---|---|---|
| student_id | learner_code | payer_id | Không dùng trực tiếp |
| student_name | full_name | Không cần | Không bắt buộc |
| course_code | class_id | course_ref | Đưa vào content |
| credits | Không cần | credits | Không cần |
| semester | semester | semester | Đưa vào content |
| notification_recipient | Không cần | Không cần | recipient |
| Hai ID gốc | Giữ nguyên | Giữ nguyên | Giữ nguyên |

Đích chỉ nhận những trường phù hợp với chức năng. Finance không nhận amount do Academic tính sẵn; việc tính tiền nằm bên trong Finance. Notification nhận channel=mock và content theo quy ước giả lập. Những khác biệt về tên trường làm cho thao tác ánh xạ trở thành phần có thể quan sát của tích hợp ứng dụng, thay vì các bên tình cờ dùng cùng một cấu trúc dữ liệu.

Ở P2P, các phép đổi này nằm trong client tích hợp của Academic. Ở Hub, chúng nằm trong transformers của Hub. Cùng một phép biến đổi có thể có vị trí khác nhau mà không đổi ý nghĩa nghiệp vụ. Khi so sánh hai kiến trúc, nhóm kiểm tra cả nội dung dữ liệu gửi và thành phần phải chịu trách nhiệm bảo trì bộ ánh xạ.

## 3.7 Trạng thái và ranh giới giao dịch

Academic lưu đăng ký ở PENDING trước khi gửi. Nếu tất cả đích được bật có ACK hợp lệ, trạng thái là SUCCESS. Nếu ít nhất một đích thành công và ít nhất một đích thất bại, trạng thái là PARTIAL. Nếu không có đích thành công, hoặc đường gửi tới Hub không thực hiện được, trạng thái là FAILED. [16]

Gọi S là số đích thành công và T là số đích được bật. Quy tắc tổng hợp của một lần điều phối là: SUCCESS khi S=T; PARTIAL khi 0<S<T; FAILED khi S=0. PENDING mô tả khoảng thời gian trước khi có kết quả điều phối. T không bao gồm Hub như một đích nghiệp vụ bổ sung; Hub là trung gian của đường HUB.

Việc lưu PENDING trước gửi giúp không mất dấu yêu cầu nếu adapter gặp lỗi. Tuy nhiên, vẫn có khoảng trống nếu tiến trình dừng sau khi đích đã ghi nhưng trước khi Academic lưu kết quả tổng hợp. Mô hình chưa có bộ đối soát phục hồi cho mọi khoảng trống đó. Báo cáo vì thế không diễn giải trạng thái cục bộ như một giao dịch phân tán nguyên tử.

## 3.8 Quy tắc chống lặp và chính sách giao tiếp

Academic chặn đăng ký trùng theo bộ ba student_id, course_code và semester. Phản hồi 409 REGISTRATION_EXISTS kèm các ID cũ giúp bên gọi nhận biết yêu cầu đã có và không phát thêm event. Tại đích, cùng event_id với cùng payload trả 200 và bản ghi cũ; thay đổi payload hoặc dùng lại registration_id theo cách xung đột trả 409 EVENT_CONFLICT. [16]

Các lời gọi đích dùng timeout mặc định hai giây; Academic chờ Hub với connect/read timeout tám giây. Ngân sách này tính đến việc gọi ba đích tuần tự và phần dự phòng ở cấu hình bốn ứng dụng. Timeout của thư viện được áp dụng cho các giai đoạn kết nối/đọc, không chứng minh cận trên tuyệt đối của mọi giao dịch.

Client không tự retry POST và không tự đi theo redirect. Khi dịch vụ phục hồi, các đăng ký PARTIAL/FAILED không được tự phát lại. Chính sách này giúp thực nghiệm có hành vi xác định và tránh tạo tác động lặp ngoài kiểm soát. Nó cũng là giới hạn cần xử lý nếu đưa thiết kế vào vận hành thật.

## 3.9 Liên hệ thiết kế với tiêu chí học phần

Thiết kế đáp ứng góc nhìn kết nối bằng API, góc nhìn phối hợp bằng điều phối tới các đích, và góc nhìn nhất quán bằng kiểm tra dữ liệu/ID/trạng thái. Tính nhất quán hoàn chỉnh chỉ xuất hiện trong những ca mọi đích xử lý đúng; ca PARTIAL ghi nhận sự thiếu hụt để phân tích. Cách trình bày này bám tinh thần đánh giá kết quả nghiệp vụ của slide. [2, trang PDF 30–34; 3, trang PDF 30–33]

Tách kho dữ liệu, giữ Finance sở hữu tính phí và chỉ giao Hub trách nhiệm tích hợp là các lựa chọn thiết kế nhằm bảo vệ ranh giới ứng dụng. Các lựa chọn này tạo điều kiện so sánh hai kiến trúc trên cùng nghiệp vụ. Chương 4 trình bày vị trí các thành phần trong mã nguồn và đường đi thực tế ở từng cấu hình.

# Chương 4 Triển khai sản phẩm và quá trình thực nghiệm

## 4.1 Các thành phần đã xây dựng và môi trường chạy

Mã nguồn tách services/academic, services/lms, services/finance và services/notification theo ứng dụng. Thư mục hub chứa API, router, transformers và logger của trung gian. common chứa cấu hình, hỗ trợ HTTP và logging dùng chung. scripts cung cấp cách khởi động cụm, chạy kịch bản, đối soát và reset. Cách tổ chức này giúp người đọc lần theo trách nhiệm mà không phải suy từ tên nhánh phát triển. [16]

Các sản phẩm được tổ chức theo chức năng của ứng dụng. Phần dùng chung hỗ trợ cấu hình và giao tiếp; phần riêng giữ quy tắc nghiệp vụ hoặc cách tích hợp của từng kiến trúc. Bảng sau tóm tắt mối liên hệ giữa tệp mã và công việc đã thực hiện.

| Thành phần mã | Nội dung đã xây dựng | Vai trò trong quá trình chạy |
|---|---|---|
| Academic app và repository | Kiểm tra danh mục, chặn trùng, sinh ID, lưu PENDING và kết quả | Giữ đăng ký gốc trước và sau tích hợp |
| p2p_client.py | Chuyển dữ liệu theo từng đích, gửi HTTP, kiểm tra ACK | Thực hiện đường P2P tại nguồn |
| hub_client.py | Gửi sự kiện chung và kiểm tra phản hồi Hub | Giữ nguồn sử dụng một giao diện tích hợp |
| Hub router và transformers | Đọc tuyến gửi, ánh xạ và xử lý kết quả riêng từng đích | Thực hiện đường Hub |
| Hub logger | Lưu trạng thái, mã HTTP, lỗi và ID của lần gửi | Hỗ trợ lần theo một sự kiện |
| Các dịch vụ đích | API ghi danh, lập hóa đơn và ghi thông báo giả lập | Tạo kết quả nghiệp vụ trong DB riêng |
| Runner và công cụ đối soát | Khởi động/dừng cụm, đọc API, tổng hợp kết quả | Hỗ trợ lặp lại và kiểm tra ca thử |

| Dịch vụ | Cổng mặc định | Tệp dữ liệu |
|---|---|---|
| Integration Hub | 8000 | hub_logs.db |
| Academic | 8001 | academic.db |
| LMS | 8002 | lms.db |
| Finance | 8003 | finance.db |
| Notification | 8004 | notification.db |

Hai biến cấu hình chính là ARCH=P2P hoặc HUB và ENABLE_NOTIFICATION=0 hoặc 1. Chúng tạo ra bốn cấu hình chạy p2p_3app, hub_3app, p2p_4app và hub_4app. Mỗi lượt kiểm thử có thể dùng cổng và thư mục dữ liệu chạy thử riêng để tránh dữ liệu hoặc tiến trình của lượt trước tác động kết quả. Cổng trong bảng là quy ước demo mặc định, không phải điều kiện cố định của kiến trúc.

Các phiên bản thư viện của ứng dụng được khóa trong requirements.txt. Lượt hồi quy dùng Python 3.12.6 và Windows 11; thông tin môi trường được lưu cùng kết quả. Các lệnh chuẩn bị môi trường, chọn cấu hình và kiểm thử được trình bày trong Phụ lục B.

## 4.2 Cấu hình nền P2P với ba ứng dụng

Academic nhận yêu cầu qua POST /registrations và kiểm tra đầu vào. Sau khi lưu PENDING, p2p_client.py tạo payload LMS và Finance. Mỗi đích được gọi bằng một lần POST; kết quả được kiểm tra ACK rồi thêm vào deliveries. Academic tổng hợp kết quả, lưu trạng thái cuối và trả phản hồi cho bên gọi.

![Hình 4.1 Kiến trúc P2P ba ứng dụng](images/group_p2p_3app.png)

Nguồn hình: sơ đồ của nhóm đối chiếu với services/academic/p2p_client.py và TC-01. Bên gọi là công cụ hoặc ứng dụng khởi phát yêu cầu, không được tính vào N ứng dụng nghiệp vụ và số cạnh chuyển tiếp nội bộ.

Với cấu hình nền, có hai quan hệ Academic→LMS và Academic→Finance. Không có quan hệ LMS→Finance vì nghiệp vụ không yêu cầu LMS phát thông tin để Finance tính phí. Vì các đích không có nhu cầu trao đổi đăng ký trực tiếp với nhau, sơ đồ thực nghiệm chỉ gồm các cạnh từ nguồn đến đích.

P2P đặt trách nhiệm phối hợp tại Academic nhưng vẫn tách bộ ánh xạ khỏi quy tắc tạo đăng ký. Khi một đích trả lỗi, client ghi kết quả riêng và tiếp tục thử đích còn lại. Cách hiện thực này thể hiện một lựa chọn xử lý lỗi của nhóm; các hệ thống P2P khác có thể dùng chính sách khác tùy nghiệp vụ.

## 4.3 Cấu hình nền Hub với ba ứng dụng

Ở chế độ HUB, Academic sử dụng hub_client.py để gửi nguyên sự kiện tới POST /events/register. Client của nguồn kiểm tra cấu trúc phản hồi theo hợp đồng API nhưng không giữ danh sách tên đích, số đích hoặc bộ ánh xạ riêng cho LMS và Finance. Hub đọc route, gọi bộ ánh xạ tương ứng, gửi HTTP và ghi kết quả từng lần gửi.

![Hình 4.2 Kiến trúc Hub ba ứng dụng](images/group_hub_3app.png)

Nguồn hình: sơ đồ của nhóm đối chiếu với services/academic/hub_client.py, hub/router.py và TC-02. Hub là thành phần tích hợp bổ sung, không nằm trong N=3 ứng dụng nghiệp vụ.

Cấu hình nền Hub có ba quan hệ: Academic→Hub, Hub→LMS và Hub→Finance. Yêu cầu từ nguồn vào Hub là một phần của luồng nghiệp vụ dù không xuất hiện trong nhật ký tới đích của Hub. Hai bản ghi lần gửi ở Hub tương ứng với hai lần gọi đích.

Client nguồn vẫn phải kiểm tra tính hợp lệ của phản hồi Hub, gồm ID gốc, cấu trúc deliveries, trạng thái và mã lỗi. Điều này minh họa việc giảm phụ thuộc cấu trúc dữ liệu đích nhưng giữ phụ thuộc hợp đồng API trung gian. Nếu Hub trả một cấu trúc phản hồi không nhất quán, Academic đánh dấu lỗi thay vì tin vào một trạng thái tổng hợp không có căn cứ.

## 4.4 Mở rộng P2P thêm Notification

Notification được triển khai thành dịch vụ độc lập với POST /notify, lưu người nhận, kênh mock, nội dung và các ID gốc. Trong bản mở rộng P2P, Academic thêm phần ánh xạ và gửi yêu cầu tới dịch vụ này. Kết quả thành công mang trạng thái SIMULATED và notification_id để client kiểm tra ACK.

![Hình 4.3 Kiến trúc P2P bốn ứng dụng](images/group_p2p_4app.png)

Nguồn hình: sơ đồ của nhóm đối chiếu với phần mở rộng P2P và TC-03. Cạnh mới là Academic→Notification; hai đích LMS và Finance giữ trách nhiệm cũ.

Bản so sánh trước/sau ghi nhận hai tệp mã xử lý tại Academic thay đổi: app.py bỏ chặn cấu hình bốn ứng dụng, còn p2p_client.py bổ sung bộ ánh xạ và lần gọi Notification. Event gốc đã có người nhận; cấu hình URL và cờ bật Notification cũng có sẵn. Các dịch vụ LMS, Finance và Notification được dùng lại mà không đổi logic nghiệp vụ trong bước tích hợp này. [16, docs/P2P_VS_HUB_CHANGE_DIFF.md]

Phép so sánh xét phần tích hợp khi thêm một đích đã có API. Công việc xây dựng Notification, kiểm thử và đóng gói được ghi nhận riêng với hai tệp Academic thay đổi.

## 4.5 Mở rộng Hub thêm Notification

Trong Hub, route COURSE_REGISTERED được mở rộng để có Notification khi cờ tương ứng được bật. Hub bổ sung bộ ánh xạ và quy tắc ACK cho trạng thái SIMULATED. Academic tiếp tục gửi cùng event và nhận cùng cấu trúc phản hồi; LMS và Finance tiếp tục dùng API cũ.

![Hình 4.4 Kiến trúc Hub bốn ứng dụng](images/group_hub_4app.png)

Nguồn hình: sơ đồ của nhóm đối chiếu với hub/routes.json, hub/transformers.py, hub/router.py và TC-04. Cấu hình có bốn cạnh nội bộ và ba lần gửi từ Hub tới các đích.

Bản so sánh của bước mở rộng Hub tập trung vào hub/router.py, hub/routes.json và hub/transformers.py. Cờ ENABLE_NOTIFICATION quyết định route Notification có hoạt động trong cấu hình chạy hay không. Khi bật bốn ứng dụng mà thiếu route hợp lệ, cấu hình bị từ chối thay vì âm thầm chạy thiếu đích. [16, evidence/TC-04/diff_hub.txt]

Trong bước mở rộng này, thay đổi tích hợp nằm tại Hub vì sự kiện ban đầu đã đủ ngữ cảnh và client nguồn không gắn cố định danh sách đích. Nếu dịch vụ mới cần thêm thông tin, hợp đồng sự kiện có thể phải mở rộng.

## 4.6 Trình tự của một giao dịch thành công

Một luồng thành công bắt đầu bằng yêu cầu hợp lệ và bản ghi PENDING tại Academic. Các ID gốc được đưa vào event, bộ ánh xạ và phản hồi của từng đích. LMS trả ENROLLED, Finance trả CREATED cùng thông tin hóa đơn, còn Notification trả SIMULATED nếu được bật. ACK được kiểm tra trước khi đánh dấu lần gửi thành công.

![Hình 4.5 Trình tự P2P cấu hình nền thành công trong TC 01](images/group_sequence_tc01.png)

Nguồn hình: nhóm dựng từ docs/diagrams/sequence_p2p_vs_hub.mmd. Các mũi tên phản hồi mô tả kết quả cùng lời gọi, không được đếm thành các quan hệ tích hợp bổ sung.

Ở Hub, có thêm lời gọi Academic→Hub. Hub thực hiện các bước gửi đích tuần tự rồi trả cấu trúc phản hồi. Việc có một event nghiệp vụ không có nghĩa chỉ có một yêu cầu HTTP trong toàn hệ thống. Một event có thể được chuyển thành nhiều yêu cầu và nhiều bản ghi cục bộ liên kết bằng cùng ID.

Cuối luồng, Academic trả 201/SUCCESS nếu tất cả đích được bật có ACK hợp lệ. Để kết luận đúng dữ liệu, công cụ đối soát đọc bản ghi sau xử lý. Phản hồi hợp lệ là một lớp kiểm tra, còn bản ghi thực tại đích cung cấp căn cứ bổ sung về hiệu ứng đã tạo ra.

## 4.7 Hub ngừng hoạt động

TC-05 chủ động dừng Hub trước khi gửi một đăng ký hợp lệ trong cấu hình Hub bốn ứng dụng. Academic vẫn hoạt động và các đích vẫn có thể trả health 200. Vì nguồn chỉ gửi qua Hub, event không tới LMS, Finance hoặc Notification. Academic lưu FAILED và trả 503 theo hợp đồng API.

![Hình 4.6 Trình tự khi Hub ngừng trong TC 05](images/group_sequence_tc05.png)

Nguồn hình: sơ đồ trình tự của nhóm, đối chiếu hồ sơ TC-05. Đích còn hoạt động nhưng không có sự kiện mới, giúp phân biệt gián đoạn đường tích hợp với việc tất cả ứng dụng cùng sập.

Sau khi Hub được khởi động lại, hệ thống không tự gửi lại event cũ. Đối soát không thấy dữ liệu mới tại các đích cho đăng ký đó. Tình huống này chứng minh hai đặc điểm khác nhau: Hub đơn lẻ là SPOF của luồng đã xét, và mô hình hiện tại chưa có cơ chế lưu/gửi bù event sau lỗi.

## 4.8 Finance lỗi và trạng thái một phần

Khi Finance dừng trong P2P, Academic vẫn thử LMS và Notification. Khi Finance dừng trong Hub, Hub tiếp tục gửi tới các đích còn lại và ghi kết quả riêng. Cả hai đường có thể tạo dữ liệu tại một số đích nhưng thiếu hóa đơn. Academic phản ánh tình huống đó bằng PARTIAL thay vì SUCCESS.

![Hình 4.7 Trình tự Hub khi Finance không khả dụng trong TC 07](images/group_sequence_tc07.png)

Nguồn hình: sơ đồ trình tự của nhóm, đối chiếu TC-07. Lỗi TIMEOUT là kết quả trong hồ sơ ca cụ thể; cách báo lỗi mạng thực tế có thể khác tùy điều kiện và vẫn phải theo hợp đồng API.

Không có rollback xuyên dịch vụ trong hiện thực. Bản ghi LMS và Notification đã tạo vẫn tồn tại khi Finance lỗi. Việc bật lại Finance cũng không tự tạo hóa đơn bị thiếu. Nhận xét này quan trọng với thiết kế phục hồi: một quy trình thực tế cần biết nên giữ ghi danh và bổ sung hóa đơn, hay thực hiện hành động bù theo chính sách nghiệp vụ.

## 4.9 Ghi nhật ký và đối soát

Nhật ký Hub tập trung các lần gửi đích theo event_id, target, status, http_status, error và duration_ms. Người đọc có thể lọc một event để thấy LMS thành công, Finance lỗi và Notification thành công. Thông tin này giúp xác định bước cần kiểm tra tiếp, nhưng không thay cho bản ghi nghiệp vụ tại từng đích.

P2P cũng có deliveries tại Academic và log riêng của các dịch vụ. Kết quả P2P vì thế vẫn có thể được lần theo tại nguồn và các dịch vụ. Khác biệt của mô hình là Hub cung cấp một điểm tập hợp lần gửi tới đích, còn P2P giữ trách nhiệm tổng hợp tại nguồn. Khi quy mô lớn hơn, cả hai đều có thể cần công cụ log hoặc tracing tập trung.

Đối soát sử dụng API đọc của từng ứng dụng thay vì truy cập chéo tệp SQLite. Cách này giữ ranh giới sở hữu dữ liệu, đồng thời kiểm tra được điều mà một ứng dụng khác có thể quan sát qua hợp đồng. Các thao tác đọc và kiểm tra sức khỏe được ghi nhận riêng với những lần POST nghiệp vụ trong sơ đồ.

## 4.10 Khởi động tái lập và reset

Runner của nhóm cung cấp cách tạo cụm dịch vụ theo từng cấu hình chạy và dọn tiến trình sau kiểm tra. Khi chạy thủ công bằng nhiều terminal, cần nạp cấu hình chạy đúng trong từng terminal. Tệp .env.example chỉ là mẫu; ứng dụng không tự nạp .env. Phụ lục B trình bày các lệnh chạy theo cách cấu hình này.

Reset phải tác động đúng thư mục dữ liệu chạy thử của cấu hình chạy đã chọn và nên được xem trước. Nếu một DB của lượt cũ được dùng lại, dữ liệu trùng hoặc số lượng bản ghi có thể khiến người kiểm tra hiểu nhầm kết quả. Ngược lại, nếu reset giữa lúc chưa lưu bằng chứng, dữ liệu cần đối soát sẽ bị thay bằng một trạng thái khác. Tái lập vì thế bao gồm cả quản lý dữ liệu và tiến trình, ngoài việc chạy lệnh khởi động.

## 4.11 Minh họa một giao dịch hoàn chỉnh

Để theo dõi quá trình từ đầu vào đến dữ liệu tại đích, phần này sử dụng hồ sơ đối soát Hub bốn ứng dụng ngày 03/12/2026. Đây là một lượt chạy đã lưu bằng chứng, với đầu vào SV001 đăng ký THHT01 trong kỳ 2026-1. Trước khi gửi, các tập dữ liệu liên quan của cụm thử nghiệm đều rỗng. [17]

Nguồn dữ liệu: evidence/cmp01_review_20261203/http/hub_4app/run.json.

Yêu cầu ban đầu chỉ gồm ba trường student_id, course_code và semester. Academic lấy tên, số tín chỉ và người nhận thông báo từ danh mục, sinh hai ID và lưu đăng ký ở PENDING. Sự kiện sau đây được trích từ bản ghi Academic của chính lượt chạy đó.

```json
{
  "event_id": "3e70ca18-fb07-4b93-aaaf-97234e869260",
  "registration_id": "5312b990-3b8b-44f5-8c5b-7c1eb0869ed5",
  "occurred_at": "2026-12-03T15:37:11.485725+00:00",
  "event_type": "COURSE_REGISTERED",
  "payload": {
    "student_id": "SV001",
    "course_code": "THHT01",
    "semester": "2026-1",
    "student_name": "Sinh viên giả lập 01",
    "credits": 3,
    "notification_recipient": "sv01@demo.example"
  }
}
```

Hub nhận sự kiện rồi tạo dữ liệu riêng cho từng API. LMS nhận learner_code=SV001 và class_id=THHT01 để tạo ghi danh. Finance nhận payer_id=SV001, course_ref=THHT01, credits=3 và semester=2026-1; sau khi tra đơn giá 500.000 đồng, dịch vụ tạo hóa đơn 1.500.000 đồng. Notification nhận người nhận sv01@demo.example, nội dung đăng ký và hai ID gốc.

| Nơi kiểm tra | Kết quả đã lưu | Cách liên kết với đăng ký |
|---|---|---|
| Academic | Một đăng ký, integration_status=SUCCESS | Giữ event_id và registration_id của sự kiện |
| LMS | Một ghi danh, status=ENROLLED | learner_code=SV001, class_id=THHT01 và hai ID khớp |
| Finance | Một hóa đơn CREATED, amount=1.500.000 VND | Người nộp, học phần, kỳ và hai ID khớp |
| Notification | Một thông báo SIMULATED | Đúng người nhận và hai ID gốc |
| Nhật ký Hub | Ba lần gửi SUCCESS tới LMS, Finance, Notification | Cùng event_id, phản ánh kết quả từng đích |

Kết quả cho thấy chuỗi xử lý đã tạo được các bản ghi liên quan và giữ được danh tính đăng ký qua những cấu trúc dữ liệu khác nhau. Finance tính tiền tại dịch vụ sở hữu quy tắc, còn Hub chỉ chuyển đổi và gửi dữ liệu. Đây là cách thiết kế được kiểm chứng bằng một trường hợp cụ thể, bên cạnh các ca tự động của bộ kiểm thử.

## 4.12 Những vấn đề xử lý trong quá trình triển khai

Các ứng dụng dùng tên trường và quy tắc khác nhau. Phần triển khai xử lý bằng các hàm ánh xạ riêng cho từng đích, giữ API đích ổn định. Cùng một phép chuyển đổi được đặt tại Academic trong P2P và tại Hub trong kiến trúc trung gian.

Yêu cầu đăng ký trùng được phân biệt với thông điệp gửi lặp. Academic chặn trùng theo sinh viên–học phần–kỳ; các đích kiểm tra event_id và nội dung. Kiểm thử theo dõi số bản ghi sau bước tạo mới, nhận lặp và nhận dữ liệu xung đột.

Khi Finance dừng, kết quả được lưu riêng từng đích để phản ánh PARTIAL, còn LMS và Notification vẫn được thử. Hóa đơn thiếu không tự xuất hiện sau khi Finance chạy lại, cho thấy phần phục hồi cần phát triển thêm. Các lượt chạy được tách cổng và dữ liệu, đối soát qua API và dọn bằng runner để hỗ trợ kiểm tra lại.

# Chương 5 Kết quả thực nghiệm và thảo luận

## 5.1 Môi trường và cách ghi nhận kết quả

Lượt hồi quy ngày 05/12/2026 kiểm tra bản hợp nhất 798cc5e trên Windows 11, Python 3.12.6. Kết quả là 282 ca kiểm thử đạt, không có ca thất bại, lỗi hoặc bỏ qua; thời gian hiển thị của pytest là 178,96 giây. Kiểm tra pip check không phát hiện phụ thuộc bị hỏng. JUnit và thông tin lượt chạy được lưu để đối chiếu. [18]

Bộ kiểm thử gồm kiểm tra đơn vị, API và tích hợp HTTP nhiều tiến trình. Thời gian chạy bao gồm chuẩn bị dữ liệu, khởi động dịch vụ, kiểm tra và thu dọn, nên được dùng làm thông tin của lượt kiểm thử thay vì số đo độ trễ một đăng ký. Một cảnh báo deprecation của Starlette/TestClient được ghi nhận nhưng không làm ca kiểm thử thất bại.

Các hồ sơ TC-01–09 và CMP01 được thu thập ở những lượt trước đó. Chẳng hạn TC-05/07 ghi môi trường Windows 11, Python 3.15.0 của lượt gốc; lượt hồi quy mới dùng Python 3.12.6. Khi trình bày kết quả, thời điểm và môi trường của từng hồ sơ được giữ riêng. [17, 18]

## 5.2 Tổng hợp kết quả theo tình huống

| Ca kiểm tra | Kết quả quan sát | Ý nghĩa chính |
|---|---|---|
| TC-01 P2P ba ứng dụng | 201/SUCCESS; LMS ghi danh, Finance tạo hóa đơn | Cấu hình nền trực tiếp hoạt động |
| TC-02 Hub ba ứng dụng | 201/SUCCESS; Hub có hai lần gửi | Cấu hình nền qua trung gian hoạt động |
| TC-03 P2P bốn ứng dụng | Ba đích xử lý; Notification SIMULATED | Mở rộng trực tiếp đã hoạt động |
| TC-04 Hub bốn ứng dụng | Ba đích SUCCESS, có thông báo giả lập | Mở rộng tại Hub đã hoạt động |
| TC-05 Hub dừng | 503/FAILED; đích khỏe nhưng không ghi mới | SPOF của luồng Hub |
| TC-06 Finance dừng ở P2P | 200/PARTIAL; LMS và Notification có dữ liệu | Cô lập kết quả lỗi từng đích |
| TC-07 Finance dừng ở Hub | 200/PARTIAL; log đủ ba lần gửi | Trung gian tiếp tục các route khác |
| TC-08 Nhận lặp | 201 mới, 200 lặp, 409 xung đột | Bảo vệ hiệu ứng cục bộ tại đích |
| TC-09 Sai hoặc trùng | Validation/trùng bị chặn; đích không tăng dữ liệu | Bảo vệ đầu vào và đăng ký gốc |

Nguồn: evidence/TC-01 đến evidence/TC-09, đối chiếu bằng chứng tổng hợp và mã kiểm thử. TC-08 sử dụng API trong tiến trình với SQLite tạm; phản ánh mức kiểm tra API trong tiến trình. Các cấu hình P2P/Hub ba/bốn ứng dụng được kiểm tra riêng qua HTTP. [17]

Kết quả của một ca chỉ có ý nghĩa trong điều kiện cụ thể của ca đó. Ví dụ, TC-05 dừng Hub trước khi gửi; nó chưa kiểm tra mọi thời điểm Hub có thể lỗi trong lúc đang gửi dở. TC-07 cho thấy route độc lập tiếp tục sau lỗi Finance, nhưng chưa bao quát mọi kiểu lỗi DB, mất gói hoặc sự cố đồng thời. Những giới hạn này được dùng để xác định hướng kiểm thử tiếp theo.

## 5.3 Tương đương dữ liệu nghiệp vụ

Với cùng bộ dữ liệu hợp lệ, hai kiến trúc đều tạo đăng ký gốc, ghi danh và hóa đơn theo cùng quy tắc. Các UUID của hai lượt độc lập có thể khác nhau; tính tương đương được xét bằng các trường nghiệp vụ và việc ID liên kết nhất quán bên trong mỗi lượt. Không yêu cầu hai lần đăng ký ở hai cụm mới phải dùng cùng UUID.

Hồ sơ CMP01 sử dụng cùng đầu vào SV001–THHT01–2026-1 cho bốn cụm mới. Sau mỗi lượt thành công, kết quả đọc qua API như sau. Mỗi cấu hình là một lượt độc lập và có UUID riêng. [17, evidence/cmp01_review_20261203/http/]

| Cấu hình | Bản ghi sau xử lý | Hóa đơn VND | Log Hub |
|---|---|---|---|
| p2p_3app | 1 đăng ký, 1 ghi danh, 1 hóa đơn | 1.500.000 | Không dùng Hub |
| hub_3app | 1 đăng ký, 1 ghi danh, 1 hóa đơn | 1.500.000 | 2 lần gửi |
| p2p_4app | 1 đăng ký, 1 ghi danh, 1 hóa đơn, 1 thông báo | 1.500.000 | Không dùng Hub |
| hub_4app | 1 đăng ký, 1 ghi danh, 1 hóa đơn, 1 thông báo | 1.500.000 | 3 lần gửi |

Bốn lượt đều ghi nhận cùng người học, môn, kỳ và số tiền; hai cấu hình mở rộng có thêm bản ghi thông báo. Kết quả này xác nhận phần nghiệp vụ chung được giữ tương đương khi thay đổi đường tích hợp trong mô hình đã xây dựng.

| Dữ liệu cần kiểm tra | Tại ứng dụng sở hữu | Quan hệ phải giữ |
|---|---|---|
| Đăng ký | Academic | Đúng người, môn, kỳ và trạng thái |
| Ghi danh | LMS | learner_code và class_id khớp nguồn |
| Hóa đơn | Finance | payer_id, course_ref, credits, amount đúng |
| Thông báo | Notification | Đúng người nhận, hai ID, SIMULATED |
| Kết quả từng lần gửi | Hub hoặc Academic | Kết quả tương ứng từng đích |

Ngoài số lượng bản ghi, việc đối soát còn kiểm tra nội dung theo các trường trong bảng. Số tiền phụ thuộc học phần, số tín chỉ và đơn giá của từng ca; ID gốc được dùng để xác định đúng các bản ghi cần so sánh.

Sự tương đương này hỗ trợ kết luận hai kiến trúc có thể phục vụ cùng nghiệp vụ trong phạm vi mô hình. Nó không chứng minh hiệu năng bằng nhau hoặc cách xử lý lỗi hoàn toàn tương đương trong mọi hoàn cảnh. So sánh hiệu năng cần tải và phương pháp đo riêng; so sánh độ tin cậy rộng hơn cần thêm các điểm chèn lỗi và cơ chế phục hồi.

## 5.4 Số quan hệ và số POST nội bộ

| Cấu hình | N ứng dụng nghiệp vụ | Cạnh nghiệp vụ | POST nội bộ mỗi đăng ký thành công |
|---|---|---|---|
| p2p_3app | 3 | 2 | 2 |
| hub_3app | 3 | 3 | 3 |
| p2p_4app | 4 | 3 | 3 |
| hub_4app | 4 | 4 | 4 |

Nguồn: report/connection_counts.md và evidence/cmp01_review_20261203/http/ của bốn cấu hình chạy. Số POST áp dụng một đăng ký thành công, mỗi đích được gọi một lần, không retry; loại trừ bên gọi→Academic, health, GET đối soát và phản hồi. [17]

Kết quả khớp mô hình một nguồn C_P2P=N−1 và C_Hub=N. Hub có thêm một chặng Academic→Hub. Vì vậy, trong demo này không có bằng chứng Hub ít quan hệ hơn P2P. Bảng kết quả được đối chiếu với giả định một nguồn, trong khi công thức đủ cặp được trình bày riêng ở phần lý thuyết.

Trong mô hình đủ mọi cặp, P2P tăng bậc hai còn Hub tăng tuyến tính theo số kênh đã quy định. Đây là phân tích cấu trúc ở Chương 2. Demo ba/bốn ứng dụng chỉ xác nhận những cạnh đã triển khai và sự thay đổi khi thêm một đích. Nó minh họa cách bố trí trách nhiệm, chưa tái hiện một doanh nghiệp nơi mọi hệ thống đều trao đổi với nhau.

Số yêu cầu trùng với số cạnh trong bảng vì chỉ xét một lần gửi trên mỗi cạnh. Nếu cần gửi lại Finance, số POST quan sát có thể tăng nhưng cấu trúc kết nối vẫn giữ nguyên. Nếu yêu cầu bị chặn trước khi gửi, số POST thành công có thể thấp hơn số cạnh thiết kế. Phân biệt này cần được duy trì khi đọc ca lỗi.

## 5.5 Phạm vi thay đổi khi thêm Notification

| Khía cạnh | P2P mở rộng | Hub mở rộng |
|---|---|---|
| Thành phần tích hợp sửa | Academic app.py và p2p_client.py | Hub router.py, routes.json, transformers.py |
| Bộ ánh xạ mới | Đặt tại nguồn | Đặt tại Hub |
| Bên biết URL Notification | Client P2P của Academic | Hub |
| Nghiệp vụ LMS/Finance | Giữ nguyên | Giữ nguyên |
| Event nguồn | Giữ nguyên trong bước mở rộng đã xét | Giữ nguyên trong bước mở rộng đã xét |
| Dịch vụ Notification | Dùng lại dịch vụ đã chuẩn bị | Dùng lại cùng dịch vụ |

Nguồn: patch mở rộng P2P, bản so sánh thay đổi Hub trong TC-04 và tài liệu đối chiếu thay đổi. Số tệp phản ánh mã xử lý tích hợp của từng cấu hình nền; không cộng các tệp kiểm thử, hình báo cáo hoặc công cụ đóng gói vào để đánh giá mức phụ thuộc. [16, 17]

Ở P2P, thay đổi đích kéo theo thay đổi tại nguồn vì nguồn sở hữu phần ánh xạ và lời gọi. Ở Hub, thay đổi nằm tại trung gian. Điểm có giá trị học thuật là nơi đặt tri thức về đích và nơi phải kiểm thử lại, còn số tệp thay đổi được sử dụng như thông tin mô tả phạm vi công việc. Một tệp lớn cũng có thể chứa nhiều trách nhiệm hơn nhiều tệp nhỏ.

Điều kiện event đủ thông tin cần được nhấn mạnh. Bản mở rộng có thể giữ nguồn vì người nhận, tên, học phần và kỳ đã nằm trong event. Nếu bổ sung một dịch vụ cần dữ liệu chưa có, Hub có thể cần một nguồn bổ sung được phép truy cập hoặc yêu cầu nguồn sửa hợp đồng API. Kết quả hiện tại chứng minh lợi ích trong tình huống cụ thể, không bảo đảm nguồn sẽ không bao giờ thay đổi.

## 5.6 Phân tích SPOF và khả dụng

TC-05 ghi nhận khi Hub dừng, Academic trả 503/FAILED, các đích còn health 200 nhưng không có bản ghi mới liên quan event. Khi Hub chạy lại, dữ liệu thiếu không tự xuất hiện. Đây là bằng chứng trực tiếp cho phụ thuộc của đường tích hợp vào Hub và giới hạn gửi bù của bản hiện tại. [17, evidence/TC-05]

Hồ sơ gốc ghi thời gian phản hồi 2,2 giây trong điều kiện ca đó. Giá trị này không cho phép kết luận độ trễ trung bình của Hub, không phải mức tăng cố định do thêm Hub và không phải cam kết mọi sự cố sẽ được phản hồi trong 2,2 giây. Timeout cấu hình và thời gian quan sát là hai thông tin cần đọc riêng.

Để giảm gián đoạn, hướng phát triển có thể bổ sung Hub dự phòng và theo dõi tình trạng dịch vụ. Khi đó, cấu hình định tuyến và nhật ký cũng cần được quản lý thống nhất. Đây là nội dung cần thử nghiệm thêm trước khi đánh giá khả năng hoạt động liên tục.

P2P loại bỏ Hub trung gian nhưng vẫn phụ thuộc Academic và các đích cần thiết cho kết quả cuối. Trong mô hình này, một Finance lỗi cho PARTIAL; trong nghiệp vụ khác, Finance có thể là điều kiện bắt buộc trước khi cấp quyền vào lớp. Tính sẵn sàng cần được xác định theo chức năng dịch vụ và kết quả nghiệp vụ, không chỉ theo số tiến trình đang chạy.

## 5.7 Phân tích lỗi một phần và khả năng phục hồi

TC-06 và TC-07 đều cho thấy một Finance lỗi không ngăn LMS và Notification được thử. Hai kiến trúc cùng giữ dữ liệu đã ghi ở các đích thành công. Điểm khác là P2P tổng hợp ở Academic, còn Hub ghi và tổng hợp kết quả gửi tới từng đích trước khi trả về nguồn.

PARTIAL làm người vận hành thấy được điều đã xảy ra, nhưng mô hình chưa có một bước tự động đưa các DB về kết quả đầy đủ. Khi Finance chạy lại, truy vấn theo event của ca lỗi vẫn không có hóa đơn. Hệ thống phải có yêu cầu xử lý lại, đối soát hoặc bù trừ được thiết kế riêng nếu muốn khôi phục đúng. [17, evidence/TC-06, evidence/TC-07]

Tình huống phản hồi bị mất sau khi đích đã ghi cần được cân nhắc trong hướng phát triển. Gửi lại toàn bộ với ID mới có thể tạo tác động lặp, còn chỉ nhìn trạng thái FAILED ở nguồn có thể dẫn tới nhận định sai rằng đích chưa làm gì. Giữ ID ổn định, truy vấn tình trạng đích và quy định retry idempotent là các yếu tố cần phối hợp.

Mặt nghiệp vụ cũng cần quyết định rõ. Nếu muốn hủy ghi danh khi chưa tạo hóa đơn, cần một API và chính sách bù trừ hợp lệ tại LMS. Xóa trực tiếp dòng DB của LMS từ Hub sẽ phá ranh giới đã thiết kế. Nếu muốn giữ ghi danh và thu phí sau, cần trạng thái chờ cùng thời hạn hoặc cơ chế cảnh báo. Mô hình học tập chưa chọn thay các chính sách vận hành này.

## 5.8 Chống lặp và kiểm tra hợp đồng

TC-08 xác nhận ba API đích tạo mới với 201, trả bản ghi cũ với 200 khi nhận cùng payload và trả 409 khi nội dung hoặc danh tính xung đột theo hợp đồng API. Số dòng không tăng ở các bước nhận lặp/xung đột. TC-09 bảo vệ đăng ký gốc và dữ liệu không hợp lệ để tránh phát sinh thêm sự kiện phía sau. [17]

Các kiểm tra ACK bổ sung một lớp bảo vệ khác: 2xx có ID sai hoặc thiếu ID bản ghi không được tính SUCCESS. Nếu chỉ kiểm tra mã HTTP, cả hai kiến trúc đều có thể báo thành công cho một phản hồi không đại diện đăng ký đang xét. Kết quả đúng cần đúng ở mức giao tiếp, cấu trúc và ý nghĩa của hợp đồng API.

Cơ chế chống lặp hiện có bảo vệ bản ghi tại từng dịch vụ. Để hoàn tất các giao dịch còn thiếu sau lỗi, hệ thống vẫn cần một quy trình gửi lại có kiểm soát và thêm các ca kiểm thử khi nhiều yêu cầu đến đồng thời.

## 5.9 Ma trận đánh giá kiến trúc

| Tiêu chí | Nhận xét về P2P trong mô hình | Nhận xét về Hub trong mô hình |
|---|---|---|
| Cấu trúc nhỏ | Ít chặng, dễ lần theo tại nguồn | Thêm API trung gian và một chặng |
| Phụ thuộc đích | Nguồn giữ địa chỉ API và bộ ánh xạ | Chuyển địa chỉ và bộ ánh xạ đích sang Hub |
| Mở rộng Notification | Sửa phần tích hợp Academic | Sửa phần tích hợp Hub |
| Theo dõi kết quả | Kết quả gửi tại nguồn và nhật ký dịch vụ | Log tới đích tập trung tại Hub |
| Lỗi đích | Có thể tiếp tục đích khác theo chính sách | Có thể tiếp tục route khác theo chính sách |
| Lỗi trung gian | Không có Hub; vẫn phụ thuộc nguồn | Hub đơn lẻ làm gián đoạn luồng |
| Tách thời gian | Chưa có vì dùng HTTP đồng bộ | Chưa có vì dùng HTTP đồng bộ |
| Tự phục hồi | Chưa tự gửi lại hoặc hoàn tác | Chưa tự gửi lại hoặc hoàn tác |

Ma trận cho thấy thay đổi cấu trúc không tự quyết định mọi thuộc tính chất lượng. Cùng chính sách timeout và tổng hợp độc lập có thể được áp dụng ở cả nguồn P2P lẫn Hub. Lợi ích Hub thể hiện rõ ở phạm vi trách nhiệm, còn khả năng chịu lỗi cần thêm thiết kế vận hành và phục hồi.

Với bài toán một nguồn, ít đích và thay đổi thấp, P2P là phương án dễ triển khai và quản lý. Khi có nhiều nguồn/đích, cấu trúc dữ liệu thay đổi hoặc cần áp chính sách tập trung, Hub có thể phù hợp hơn nếu nhóm vận hành kiểm soát được trung gian. Nếu yêu cầu tiếp nhận bền khi đích ngừng, cần đánh giá thêm messaging thay vì chỉ đổi tên Hub HTTP thành broker.

## 5.10 Giới hạn thực nghiệm và ý nghĩa kết quả

Thực nghiệm sử dụng dữ liệu nhỏ, một máy và các ca có kiểm soát. Chưa có phép đo tải lớn, lỗi mạng ngẫu nhiên hoặc triển khai nhiều máy. Bốn cấu hình chạy và các ca kiểm thử xác nhận chức năng hiện có; việc đánh giá hiệu năng, bảo mật và phục hồi cần được thực hiện riêng nếu mở rộng sản phẩm.

Các công thức kết nối chỉ đếm cấu trúc theo giả định. Mô hình một nguồn chưa thể hiện toàn bộ khó khăn phối hợp của một doanh nghiệp nhiều phòng ban. So sánh thay đổi cũng được thực hiện trên cấu hình nền có sẵn Notification và event đủ thông tin; kết quả sẽ khác nếu phải phát triển tất cả từ đầu hoặc thay đổi nghiệp vụ sâu hơn.

Trong phạm vi đã kiểm tra, kết quả cho phép đối chiếu vị trí ánh xạ/định tuyến, phạm vi sửa khi mở rộng và hành vi khi có lỗi. Những quan sát này là cơ sở để liên hệ lựa chọn thiết kế với hoạt động của sản phẩm, đồng thời xác định các nội dung cần kiểm tra thêm.

# Chương 6 Kết luận và hướng phát triển

## 6.1 Kết quả thực hiện

Đề tài đã xây dựng một mô hình đăng ký học phần gồm các dịch vụ nghiệp vụ độc lập, đường tích hợp trực tiếp và đường tích hợp qua Hub. Các thành phần hỗ trợ bao gồm hợp đồng API, dữ liệu giả lập, cấu hình chạy, nhật ký, công cụ đối soát và bộ kiểm thử. Bốn cấu hình ba/bốn ứng dụng đã được kiểm tra bằng trao đổi HTTP và bản ghi tại từng dịch vụ.

Kết quả thành công cho thấy hai kiến trúc cùng tạo được đăng ký, ghi danh và hóa đơn theo quy tắc chung. Với đầu vào SV001–THHT01–2026-1 trong CMP01, bốn cấu hình đều tạo hóa đơn 1.500.000 đồng; hai cấu hình mở rộng có thêm thông báo giả lập. Mã nguồn và dữ liệu lưu cho phép liên kết kết quả qua event_id và registration_id.

Phần mở rộng Notification làm rõ sự khác nhau về nơi thay đổi: P2P sửa phần tích hợp tại Academic, còn Hub sửa phần định tuyến và ánh xạ tại trung gian. Trong mô hình một nguồn, số quan hệ P2P là hai/ba và Hub là ba/bốn tương ứng ba/bốn ứng dụng. Những số liệu này được giải thích theo cấu trúc đã triển khai.

## 6.2 Nhận xét rút ra từ thử nghiệm

Quá trình thực hiện cho thấy cùng một nghiệp vụ có thể được tổ chức theo những đường tích hợp khác nhau. Sự khác biệt quan trọng nằm ở việc thành phần nào biết đích, chuyển đổi dữ liệu và quản lý kết quả. P2P dễ lần theo ở quy mô nhỏ; Hub tập trung các trách nhiệm tích hợp và tạo điều kiện giữ nguồn ổn định trong trường hợp mở rộng đã xét.

Các ca lỗi cho thấy cần theo dõi kết quả đến mức từng đích. Hub dừng làm gián đoạn luồng đi qua Hub dù các đích vẫn hoạt động. Finance lỗi tạo kết quả PARTIAL ở cả hai kiến trúc; những bản ghi đã thành công vẫn được giữ. Vì vậy, một API có phản hồi chưa đủ để kết luận toàn bộ nghiệp vụ đã hoàn tất.

Việc xây dựng bộ ánh xạ, kiểm tra ACK và đối soát ID giúp cụ thể hóa các khái niệm EAI, coupling và tính nhất quán dữ liệu trong học phần. Những nhận xét về ưu điểm và hạn chế được rút ra từ chức năng, mã nguồn và các ca thử hiện có, gắn với điều kiện của mô hình.

## 6.3 Hạn chế và hướng phát triển

Mô hình hiện dùng HTTP đồng bộ, một Hub, dữ liệu nhỏ và môi trường thử nghiệm một máy. Chưa có retry, gửi bù hoặc rollback tự động. Các kiểm tra đã thực hiện xác nhận chức năng trong phạm vi ca thử; chưa đánh giá tải lớn hoặc khả dụng nhiều máy.

Hướng phát triển trước hết là bổ sung cách theo dõi và xử lý các đăng ký PARTIAL/FAILED. Cơ chế gửi lại cần giữ ID ổn định và phối hợp với chống lặp tại đích. Retry có giới hạn phù hợp với lỗi tạm thời; Circuit Breaker có thể được xem xét nếu cần hạn chế gọi liên tục tới đích đang lỗi. Hai cơ chế này là đề xuất, chưa thuộc phần đã triển khai. [14, 15]

Nếu sử dụng ngoài môi trường học tập, cần bổ sung xác thực, phân quyền, bảo vệ đường truyền và sao lưu dữ liệu. Việc mở rộng số dịch vụ hoặc chuyển sang messaging cũng cần thêm các ca kiểm thử phục hồi và một phương pháp đo tải cụ thể. Các nội dung này được đặt sau khi hoàn thiện yêu cầu chức năng hiện có.

## 6.4 Kết luận

Kết quả của đề tài đáp ứng mục tiêu tìm hiểu và minh họa P2P với Hub-and-Spoke thông qua một sản phẩm tích hợp có thể chạy lại. Phần triển khai và kiểm thử giúp làm rõ vị trí xử lý dữ liệu, phạm vi sửa khi thêm ứng dụng và tác động của sự cố. Việc lựa chọn kiến trúc cần gắn với nhu cầu trao đổi, mức độ thay đổi và khả năng vận hành của từng hệ thống cụ thể.

# Tài liệu tham khảo

[1] Nguyễn Huy Trung. Slide Tiết 1 học phần Nhập môn Tích hợp Hệ thống RIPT1305. Tài liệu học phần do giảng viên cung cấp, 29 trang PDF. Sử dụng các trang 12–19 và tình huống đăng ký học phần. Đối chiếu ngày 05/12/2026.

[2] Nguyễn Huy Trung. Slide Tiết 2 học phần Nhập môn Tích hợp Hệ thống RIPT1305. Tài liệu học phần, 79 trang PDF. Các phần EAI, silo, kiến trúc, coupling, chi phí và tích hợp dọc/ngang. Đối chiếu ngày 05/12/2026.

[3] Nguyễn Huy Trung. Slide Tiết 3 học phần Nhập môn Tích hợp Hệ thống RIPT1305. Tài liệu học phần, 41 trang PDF. Các phần vòng đời, yêu cầu, đánh giá và tình huống lỗi. Đối chiếu ngày 05/12/2026.

[4] Nguyễn Huy Trung. Slide Tiết 4 học phần Nhập môn Tích hợp Hệ thống RIPT1305. Tài liệu học phần, 74 trang PDF. Các góc nhìn và mức tích hợp, coupling/cohesion. Đối chiếu ngày 05/12/2026.

[5] Nguyễn Huy Trung. Slide Tiết 5 học phần Nhập môn Tích hợp Hệ thống RIPT1305. Tài liệu học phần, 47 trang PDF. Middleware, đồng bộ/bất đồng bộ và các phong cách tích hợp. Đối chiếu ngày 05/12/2026.

[6] Nick Gallagher và Michael Goodwin, IBM. What is enterprise application integration. https://www.ibm.com/think/topics/enterprise-application-integration. Truy cập ngày 05/12/2026.

[7] Gregor Hohpe và Bobby Woolf. Introduction to Integration Styles. Enterprise Integration Patterns. https://www.enterpriseintegrationpatterns.com/patterns/messaging/IntegrationStylesIntro.html. Truy cập ngày 05/12/2026.

[8] Gregor Hohpe và Bobby Woolf. Canonical Data Model. Enterprise Integration Patterns. https://www.enterpriseintegrationpatterns.com/patterns/messaging/CanonicalDataModel.html. Truy cập ngày 05/12/2026.

[9] Gregor Hohpe và Bobby Woolf. Message Translator. Enterprise Integration Patterns. https://www.enterpriseintegrationpatterns.com/patterns/messaging/MessageTranslator.html. Truy cập ngày 05/12/2026.

[10] Gregor Hohpe và Bobby Woolf. Message Router. Enterprise Integration Patterns. https://www.enterpriseintegrationpatterns.com/patterns/messaging/MessageRouter.html. Truy cập ngày 05/12/2026.

[11] Gregor Hohpe và Bobby Woolf. Message Broker. Enterprise Integration Patterns. https://www.enterpriseintegrationpatterns.com/patterns/messaging/MessageBroker.html. Truy cập ngày 05/12/2026.

[12] Gregor Hohpe và Bobby Woolf. Idempotent Receiver. Enterprise Integration Patterns. https://www.enterpriseintegrationpatterns.com/patterns/messaging/IdempotentReceiver.html. Truy cập ngày 05/12/2026.

[13] Roy Fielding, Mark Nottingham và Julian Reschke, biên tập. HTTP Semantics. RFC 9110, tháng 6/2022, mục 9.2.2. https://www.rfc-editor.org/rfc/rfc9110.html. Truy cập ngày 05/12/2026.

[14] Microsoft. Retry pattern. Azure Architecture Center. https://learn.microsoft.com/en-us/azure/architecture/patterns/retry. Truy cập ngày 05/12/2026.

[15] Microsoft. Circuit Breaker pattern. Azure Architecture Center. https://learn.microsoft.com/en-us/azure/architecture/patterns/circuit-breaker. Truy cập ngày 05/12/2026.

[16] Nhóm 16. Mã nguồn và hợp đồng mô hình so sánh P2P với Hub-and-Spoke. Phiên bản tích hợp 798cc5e; gồm docs/API_CONTRACT.md, data/seed_data.json, services/, hub/ và docs/P2P_VS_HUB_CHANGE_DIFF.md. https://github.com/anh150926/nhap-mon-tich-hop-he-thong-chu-de-5/tree/798cc5ea82d5a6f0c3ed9a15a6a06acedb2ce361. Đối chiếu ngày 05/12/2026.

[17] Nhóm 16. Hồ sơ thực nghiệm TC-01–TC-09, CMP01 và tích hợp ngày 04/12/2026. Các thư mục evidence/ và bảng report/connection_counts.md trong mã nguồn kèm báo cáo. Giữ metadata và môi trường của từng lượt chạy gốc. Đối chiếu ngày 05/12/2026.

[18] Nhóm 16. Kết quả hồi quy bản hợp nhất ngày 05/12/2026. evidence/bao_cao_tong_20261205/pytest.xml và run.json; commit được kiểm tra 798cc5e, Python 3.12.6, 282 ca kiểm thử đạt. Hồ sơ kèm mã nguồn.

[19] Gregor Hohpe và Bobby Woolf. File Transfer. Enterprise Integration Patterns. https://www.enterpriseintegrationpatterns.com/patterns/messaging/FileTransferIntegration.html. Truy cập ngày 05/12/2026.

[20] Gregor Hohpe và Bobby Woolf. Shared Database. Enterprise Integration Patterns. https://www.enterpriseintegrationpatterns.com/patterns/messaging/SharedDataBaseIntegration.html. Truy cập ngày 05/12/2026.

[21] Gregor Hohpe và Bobby Woolf. Remote Procedure Invocation. Enterprise Integration Patterns. https://www.enterpriseintegrationpatterns.com/patterns/messaging/EncapsulatedSynchronousIntegration.html. Truy cập ngày 05/12/2026.

[22] Gregor Hohpe và Bobby Woolf. Messaging. Enterprise Integration Patterns. https://www.enterpriseintegrationpatterns.com/patterns/messaging/Messaging.html. Truy cập ngày 05/12/2026.

# Phụ lục A Dữ liệu và thông điệp minh họa

## A.1 Yêu cầu đăng ký

Ví dụ sau dùng dữ liệu giả lập để giải thích hợp đồng API, được tách khỏi các phản hồi thực nghiệm trong Chương 4 và Chương 5. Bên gọi chỉ gửi danh tính người học, học phần và kỳ. Số tín chỉ được Academic lấy từ danh mục; đơn giá được Finance tra trong dữ liệu của mình.

```json
{
  "student_id": "SV001",
  "course_code": "THHT01",
  "semester": "2026-1"
}
```

## A.2 Các trường của event và phản hồi

Sự kiện gồm event_id, registration_id và occurred_at do Academic sinh, cùng event_type=COURSE_REGISTERED. Phần payload chứa thông tin người học, học phần, học kỳ, số tín chỉ và người nhận thông báo. Cấu trúc đầy đủ có trong data/examples/academic_event.json; một sự kiện thực tế được trình bày ở Mục 4.11.

| Thành phần phản hồi | Ý nghĩa khi đối soát |
|---|---|
| event_id | Phải khớp sự kiện đang kiểm tra |
| registration_id | Phải khớp đăng ký gốc |
| integration_status | Đọc cùng deliveries và HTTP status |
| deliveries | Kết quả từng đích; gồm target, status và thông tin lỗi |
| ID bản ghi đích | Dùng xác minh hiệu ứng xử lý tại ứng dụng sở hữu |

## A.3 Diễn giải dữ liệu sau lỗi

Trong một ca Finance lỗi có LMS thành công, việc thiếu invoice không phải lý do đổi enrollment thành thất bại trong hồ sơ quan sát. Hai hiệu ứng được ghi đúng như đã xảy ra. Nếu muốn thay đổi dữ liệu sau đó, cần một nghiệp vụ khôi phục riêng có căn cứ và bằng chứng, thay vì sửa lại hồ sơ của lượt chạy gốc.

# Phụ lục B Hướng dẫn tái lập

## B.1 Chuẩn bị môi trường

Chạy từ thư mục gốc mã nguồn trong PowerShell. Hướng dẫn đã có bằng chứng trên Python 3.12.6 và Windows 11. Với đường dẫn tiếng Việt, đặt UTF-8 cho đầu ra Python để việc in đường dẫn không gây lỗi encoding.

```powershell
$env:PYTHONIOENCODING = 'utf-8'
python --version
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
```

## B.2 Kiểm tra bốn cấu hình chạy

Runner khởi tạo và dọn cụm kiểm thử theo cấu hình chạy. Cần đọc README nếu muốn chạy thủ công bằng nhiều terminal; phải nạp common/Set-DemoProfile.ps1 đúng ở từng terminal dịch vụ. File .env không tự được nạp.

```powershell
.\.venv\Scripts\python.exe scripts\run_scenarios.py --profile p2p_3app
.\.venv\Scripts\python.exe scripts\run_scenarios.py --profile hub_3app
.\.venv\Scripts\python.exe scripts\run_scenarios.py --profile p2p_4app
.\.venv\Scripts\python.exe scripts\run_scenarios.py --profile hub_4app
```

## B.3 Chạy kiểm thử và đọc kết quả

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe scripts\run_dup01.py
.\.venv\Scripts\python.exe -m pytest -q tests\test_e2e_hub_failh.py
```

Công cụ scripts/compare_results.py đọc kết quả khi cụm dịch vụ tương ứng đang chạy. Yêu cầu, phản hồi, nhật ký và dữ liệu trước/sau được đối chiếu theo cùng ID. Trước khi reset, chế độ xem trước theo README giúp xác định đúng cấu hình và thư mục dữ liệu cần dọn.

# Phụ lục C Chỉ mục bằng chứng và đóng góp nhóm

## C.1 Chỉ mục tra cứu

| Nội dung | Đường dẫn tương đối trong mã nguồn |
|---|---|
| Hợp đồng API và quy tắc lỗi | docs/API_CONTRACT.md |
| Dữ liệu và ca đầu vào | data/seed_data.json; data/test_cases.json |
| Cấu hình nền và mở rộng | evidence/TC-01 đến evidence/TC-04 |
| Hub và Finance ngừng | evidence/TC-05; TC-06; TC-07 |
| Nhận lặp và validation | evidence/TC-08; evidence/TC-09 |
| Đối soát bốn cấu hình chạy | evidence/cmp01_review_20261203/ |
| Thay đổi khi mở rộng | docs/P2P_VS_HUB_CHANGE_DIFF.md |
| Hồi quy ngày 05/12 | evidence/bao_cao_tong_20261205/ |

## C.2 Phân công theo sản phẩm

| Thành viên | Mã sinh viên | Phạm vi phụ trách trong kế hoạch |
|---|---|---|
| Nguyễn Lê Anh | B24DCCC020 | Hợp đồng API, Academic, client/P2P, nội dung nền tảng và tổng hợp bàn giao |
| Nguyễn Quang Hoàng | B24DCCC127 | LMS, định tuyến và ánh xạ tại Hub, nội dung Hub, môi trường và hướng dẫn |
| Nguyễn Khánh Toàn | B24DCCC261 | Finance, Notification, logger, runner/đối soát và ghép nội dung nhóm |

Phân công được trình bày theo kế hoạch sản phẩm của nhóm. Các kết quả trong báo cáo sử dụng hồ sơ thực nghiệm và môi trường đã nêu tại Mục 5.1.

## C.3 Công cụ hỗ trợ

OpenAI Codex được sử dụng để hỗ trợ đọc mã, đối chiếu bằng chứng, soạn và dàn trang. Kết quả kiểm thử được lấy từ hồ sơ chạy; các thành viên chịu trách nhiệm kiểm tra nội dung và giải thích sản phẩm.
