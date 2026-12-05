# So sánh kiến trúc Point-to-Point và Hub-and-Spoke trong EAI

> **BẢN DỰ THẢO FINAL01 — CHƯA NGHIỆM THU M05.** Số liệu và kết luận bám theo bằng chứng được dẫn. M05 còn chờ cross-check thực tế của cả nhóm; bản này chưa phải bản nộp cuối.

**Học phần:** RIPT1305 · **Lớp:** RIPT1305-20261-02 · **Nhóm:** 16 · **Chủ đề:** 05
**Giảng viên:** TS. Nguyễn Huy Trung

## Lời mở đầu

Báo cáo so sánh tích hợp Point-to-Point và Hub-and-Spoke qua nghiệp vụ đăng ký học phần. Các nhận xét giới hạn trong mã nguồn, dữ liệu giả lập và những lượt kiểm thử có dẫn chứng; suite test không được diễn giải thành số giao dịch thật hay benchmark.

Bản này ghép sáu chương hiện có. Kết quả cài sạch/các cấu hình hiện xác nhận trên một môi trường; chưa thay cho M05 cross-check của từng thành viên. Vì vậy đây là bản để TV1 rà soát, không phải PDF được nghiệm thu hoặc xác nhận đã nộp.

## Mục lục

1. [Bài toán, mục tiêu và phạm vi](#chương-1-bài-toán-mục-tiêu-và-phạm-vi)
2. [EAI, hai kiến trúc và tiêu chí so sánh](#chương-2-eai-hai-kiến-trúc-và-tiêu-chí-so-sánh)
3. [Thiết kế chung](#chương-3-thiết-kế-chung--nghiệp-vụ-dữ-liệu-và-contract)
4. [Triển khai hai kiến trúc và mở rộng](#chương-4-triển-khai-hai-kiến-trúc-và-mở-rộng)
5. [Kiểm thử, bằng chứng và so sánh](#chương-5-kiểm-thử-bằng-chứng-và-so-sánh)
6. [Kết luận, hạn chế, hướng cải tiến và AI](#chương-6-kết-luận-hạn-chế-hướng-cải-tiến-và-ai)


# Chương 1. Bài toán, mục tiêu và phạm vi

> Phần TV1 đã chốt kỹ thuật ngày 02/12; không cần ký hình thức. Hub4/EXTH đã kiểm chứng sau PR #22; CMP01 đã được review qua bốn cấu hình ngày 03/12. Xem [quyết định](../docs/CHOT_KY_THUAT_TV1.md).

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

Ngày 04/12/2026, suite local đạt 280 test và bảy ca HTTP đều đạt, gồm đủ bốn cấu hình, Finance dừng ở P2P4 và Hub/LMS dừng trong baseline Hub. Các receipt giữ request/response, dữ liệu và kiểm tra cleanup/đóng cổng; [hồ sơ kiểm chứng](../evidence/deep_source_review_20261204/README.md). Newman 50/50 thuộc lượt ngày 02/12, không phải kết quả chạy lại ngày 04/12. Lượt kiểm tra trên một máy không thay M05 toàn nhóm.

![P2P ba ứng dụng đã kiểm chứng](../docs/diagrams/arch_p2p_3app_verified.png)

![P2P bốn ứng dụng đã kiểm chứng](../docs/diagrams/arch_p2p_4app_verified.png)

Hai sơ đồ dùng [nguồn ba app](../docs/diagrams/arch_p2p_3app_verified.mmd) và [nguồn bốn app](../docs/diagrams/arch_p2p_4app_verified.mmd), có hai/ba quan hệ trực tiếp từ Academic; caller không được đếm. Finance tự tính tiền; Notification chỉ lưu thông báo mock. Hình _design và hình Finance còn chờ ở giai đoạn trước được giữ làm lịch sử, không dùng làm hình kết quả hiện tại.

Nguồn P2P trước EXTP được giữ trong gói baseline 01/12; nguồn Hub trước EXTH được định danh ở commit 78716ca. [Đối chiếu baseline TV1](../evidence/tv1_until_0612_20261202/baseline_compare.json) cho thấy cùng nghiệp vụ tạo dữ liệu ghi danh/hóa đơn tương đương; hai lượt có UUID riêng và được liên kết trong từng kiến trúc. Đây chưa thay CMP01 so sánh đủ bốn cấu hình.

Hub đã có route Notification và TC-04 bốn app sau PR #22. CMP01 đã đối soát và được review trên bốn cấu hình. TV2 đã bàn giao FAILH TC-05/07; hai ca Hub4 nằm trong lượt tích hợp ngày 04/12 đạt 282 test, không lỗi hoặc bỏ qua ([kết quả](../evidence/git_sync_20261204/run.json)). Đây là một lượt kiểm chứng tích hợp, không thay cho từng thành viên tự chạy cross-check M05. Không có retry/replay tự động, rollback phân tán, HA hoặc bằng chứng benchmark.

## Liên kết bằng chứng P2P đã thực hiện

Ngày 01/12/2026, TV1 đã lưu baseline ba app trước và bản mở rộng bốn app sau. TC-03 có ba kết quả thành công, thông báo mock đúng người nhận; TC-06 có Finance lỗi, LMS/Notification vẫn thành công và hóa đơn không tự xuất hiện sau khôi phục. Đây là dữ liệu P2P, chưa thay đối chiếu Hub/CMP01 hoặc review. [Nguồn trước](../evidence/baseline_3app/p2p/20261201_tv1/run.json), [nguồn sau](../evidence/p2p_extension/20261201_tv1/run.json), [bảng thay đổi](../docs/P2P_VS_HUB_CHANGE_DIFF.md).

Hai quan hệ P2P trước mở rộng và ba quan hệ sau khớp mô hình một nguồn N−1. Không dùng số này làm kết quả thực nghiệm của mạng đủ cặp hoặc chứng minh Hub nhanh/chậm. Các giới hạn không rollback, không tự gửi bù và chưa kiểm chứng ba máy vẫn giữ nguyên.

# Chương 2. EAI, hai kiến trúc và tiêu chí so sánh

> Phần TV1 đã chốt kỹ thuật ngày 02/12; không cần ký hình thức. Hub4/EXTH đã kiểm chứng sau PR #22; CMP01 đã được review qua bốn cấu hình ngày 03/12. Xem [quyết định](../docs/CHOT_KY_THUAT_TV1.md).

Chủ trì: TV1 / REP01. Nội dung TV1 được đối chiếu lại ngày 02/12/2026; đã chốt kỹ thuật phần REP01 theo ủy quyền TV1 ngày 02/12. Công thức dưới đây là suy luận từ mô hình được định nghĩa; không phải số liệu thực nghiệm sau mở rộng.

## 2.1. EAI và sự độc lập của ứng dụng

EAI kết nối các ứng dụng có trách nhiệm và cách biểu diễn dữ liệu khác nhau. Tích hợp cần thống nhất thông tin trao đổi mà vẫn giữ quyền sở hữu nghiệp vụ ở từng ứng dụng. [1] Trong bài tập, Academic phát sinh đăng ký; LMS hiểu schema ghi danh; Finance hiểu schema tính phí. Việc dùng cùng HTTP/JSON không làm các schema này trở thành một schema duy nhất.

Độc lập dữ liệu được thể hiện bằng DB riêng và trao đổi qua API. Canonical event là hợp đồng tại ranh giới tích hợp, không phải quyền truy cập tùy ý dữ liệu nội bộ. Hai phía vẫn phụ thuộc vào tên trường, ý nghĩa trường, lỗi, ID và phiên bản hợp đồng; đưa Hub vào giữa không tự loại bỏ mọi coupling.

## 2.2. Mapping và routing

Mapping chuyển biểu diễn dữ liệu để một ứng dụng khác hiểu được. Mẫu Message Translator mô tả trách nhiệm chuyển đổi giữa các định dạng/interface. [2] Demo áp dụng ý tưởng này bằng adapter Python: student_name thành full_name ở LMS; student_id thành payer_id và course_code thành course_ref ở Finance. Adapter không tính tiền thay Finance.

Routing quyết định đích nhận thông tin. Mẫu Message Router tách quyết định chuyển tiếp khỏi xử lý nội dung. [3] Trong hiện thực, router phối hợp mapper trước khi gọi HTTP. Đây là vận dụng phân chia trách nhiệm ở mức code, không tuyên bố demo đã cài một nền tảng messaging đầy đủ.

## 2.3. Point-to-Point trong demo

Academic gọi trực tiếp LMS và Finance. p2p_client.py sở hữu hai adapter và lựa chọn endpoint; mỗi lời gọi có kết quả riêng. Đường P2P không chuyển qua Hub. Khi thêm một đích với schema khác, phần tích hợp tại Academic phải có adapter/lời gọi tương ứng.

Với số ứng dụng nhỏ và một nguồn, cấu trúc này dễ lần theo: một yêu cầu tạo hai lời gọi đích. Chi phí cần khảo sát khi mở rộng là số điểm cấu hình, mapper và test phải bảo trì, không chỉ số dòng code. Academic vẫn là điểm phụ thuộc của luồng đăng ký; không có Hub không có nghĩa toàn hệ thống không có điểm đơn lỗi.

Thuật ngữ P2P ở đây chỉ kiến trúc gọi API trực tiếp. Nó không được đồng nhất với mẫu *Point-to-Point Channel* trong hệ thống hàng đợi, nơi một thông điệp có thể được một consumer nhận trong số nhiều consumer.

## 2.4. Hub-and-Spoke trong demo

Academic gửi một canonical event tới Hub. Hub quyết định route, ánh xạ schema và gọi các đích. Ý tưởng trung gian tập trung phối hợp định tuyến được trình bày trong mẫu Message Broker. [4] Demo dùng HTTP đồng bộ; không có broker queue, lưu thông điệp bền vững hay cơ chế xác nhận/phát lại của một sản phẩm broker.

Lợi ích cần kiểm tra là chuyển phụ thuộc vào địa chỉ/schema đích từ Academic sang Hub. Client Academic/HUB chỉ nạp URL Academic/Hub, gửi event nguyên dạng và kiểm tra tính nhất quán của envelope phản hồi. Client không hard-code danh sách target hoặc cờ mở rộng phía Hub. Nếu một tính năng mới cần dữ liệu chưa có trong event, nguồn vẫn có thể phải đổi contract; đây là giới hạn của kết luận giảm coupling.

Một Hub đơn lẻ có thể làm gián đoạn đường tích hợp khi nó ngừng. Điều đó không chứng minh LMS/Finance đã ngừng: các API /health của đích có thể vẫn hoạt động. Các nhận xét về tập trung điều phối và phụ thuộc trung gian cũng được nêu trong tài liệu EAI của IBM. [1] HA hoặc failover chỉ là hướng cải tiến, chưa thuộc hiện thực demo.

## 2.5. Đếm quan hệ tích hợp và request

Quy ước N là số ứng dụng nghiệp vụ, gồm nguồn Academic và các đích; không tính Hub hoặc caller kiểm thử. Một quan hệ là cặp thành phần được nối cho nghiệp vụ. Request và response của cùng lời gọi không được tính thành hai quan hệ mới. GET đối soát, health và request caller vào Academic không được cộng vào số request chuyển tiếp nội bộ của một đăng ký.

Trong mô hình P2P một nguồn, mỗi đích có một quan hệ từ Academic, nên C_P2P = N − 1. Trong mô hình Hub, thêm một quan hệ Academic–Hub và giữ N − 1 quan hệ Hub–đích, nên C_Hub = N. Với một event, một lần gửi mỗi đích và không retry, số POST chuyển tiếp nội bộ kỳ vọng có cùng trị số; khi lỗi, phải ghi số lần thử thật thay vì suy từ số quan hệ.

Mô hình mọi cặp khác mô hình demo. Nếu mỗi cặp ứng dụng có một quan hệ tích hợp hai phía dùng chung, ta chọn hai ứng dụng từ N, suy ra C_mesh = N(N − 1)/2. Nếu đếm từng chiều độc lập, trị số là N(N − 1). Đó là mức tăng bậc hai theo N, không phải cấp số nhân. Các công thức này là phép đếm do nhóm suy ra từ giả định, không dùng một luồng một nguồn để chứng minh đã dựng mạng đủ cặp.

| N ứng dụng nghiệp vụ | P2P một nguồn: N−1 | Hub: N | Đủ cặp, một quan hệ mỗi cặp: N(N−1)/2 |
|---:|---:|---:|---:|
| 3 | 2 | 3 | 3 |
| 4 | 3 | 4 | 6 |
| 5 | 4 | 5 | 10 |

Như vậy trong demo nhỏ, Hub có thêm một quan hệ và một chặng HTTP. Không kết luận Hub ít quan hệ hơn P2P một nguồn. Khi diễn giải khả năng mở rộng, cần xét nơi sở hữu thay đổi và sự phụ thuộc schema, đồng thời phân biệt kết quả demo với mô hình mọi cặp.

## 2.6. Trạng thái, chống lặp và timeout

event_id liên kết một sự kiện qua các lời gọi; registration_id liên kết kết quả với đăng ký. Academic bảo vệ khóa SV/môn/kỳ và không phát lại do caller đăng ký trùng. Tại đích, contract yêu cầu cùng event_id/cùng nội dung trả bản ghi cũ và khác nội dung trả xung đột. Các quy tắc cục bộ này không tạo đảm bảo exactly-once trên toàn hệ thống.

SUCCESS, PARTIAL, FAILED là tổng hợp kết quả từng đích; PENDING ghi trước lần gửi. Khi một đích lỗi, những đích còn lại vẫn được thử. Không có giao dịch phân tán nên bản ghi có thể tồn tại không đồng đều giữa ứng dụng. Khởi động lại dịch vụ không đồng nghĩa phần dữ liệu thiếu tự được bổ sung.

Timeout mặc định của P2P và Hub–đích là 2 giây; Academic chờ Hub là 8 giây theo ngân sách ba đích tuần tự và dự phòng. Đây là connect/read timeout của thư viện, không phải chứng minh tổng giao dịch luôn kết thúc trong một giới hạn thời gian tuyệt đối. Đo latency chỉ được thực hiện với cùng dữ liệu/điều kiện và có mẫu đo nếu làm OPT01.

## 2.7. Phương pháp đối chiếu

| Tiêu chí | Bằng chứng cần có | Giới hạn diễn giải |
|---|---|---|
| Cùng nghiệp vụ | GET đăng ký/ghi danh/hóa đơn theo ID | Mock response không thay bản ghi của Finance thật |
| Quan hệ và request | Sơ đồ, endpoint trong code, log lần thử | Tách quan hệ logic khỏi số request do lỗi hoặc quan sát |
| Coupling | Import, cấu hình được đọc, vị trí mapper, contract | Hub giảm một số phụ thuộc, không xóa toàn bộ contract coupling |
| Mở rộng | Snapshot baseline riêng, diff tệp/hàm/config sau thêm Notification | Thiết kế bốn app không thay bằng chứng EXTP/EXTH |
| Lỗi một phần/SPOF | Health, response, log, dữ liệu trước/sau | Hub ngừng không đồng nghĩa mọi ứng dụng sập |
| Khả năng tái lập | Cài sạch, lệnh thật, DB/cổng riêng từng ca | Số test pass không xác nhận test TODO hoặc ca chưa chạy |

Chương 5 sử dụng dữ liệu từ các ca thực tế. [Bàn giao TV1 đến 06/12](../docs/TV1_DEN_0612.md) và [đối chiếu hai baseline](../evidence/tv1_until_0612_20261202/baseline_compare.json) ghi các kết quả tương ứng; EXTH/CMP01 bốn app có bằng chứng tại [bảng đối soát](connection_counts.md). Bản ghép hiện là dự thảo FINAL01; cần hoàn tất M05 và review trước khi phát hành bản cuối. Không dùng số mũi tên để kết luận kiến trúc nhanh/chậm.

## Liên kết bằng chứng P2P đã thực hiện

Ngày 01/12/2026, TV1 đã lưu baseline ba app trước và bản mở rộng bốn app sau. TC-03 có ba kết quả thành công, thông báo mock đúng người nhận; TC-06 có Finance lỗi, LMS/Notification vẫn thành công và hóa đơn không tự xuất hiện sau khôi phục. Đây là dữ liệu P2P, chưa thay đối chiếu Hub/CMP01 hoặc review. [Nguồn trước](../evidence/baseline_3app/p2p/20261201_tv1/run.json), [nguồn sau](../evidence/p2p_extension/20261201_tv1/run.json), [bảng thay đổi](../docs/P2P_VS_HUB_CHANGE_DIFF.md).

Hai quan hệ P2P trước mở rộng và ba quan hệ sau khớp mô hình một nguồn N−1. Không dùng số này làm kết quả thực nghiệm của mạng đủ cặp hoặc chứng minh Hub nhanh/chậm. Các giới hạn không rollback, không tự gửi bù và chưa kiểm chứng ba máy vẫn giữ nguyên.

# Chương 3. Thiết kế chung — nghiệp vụ, dữ liệu và contract

**Chủ trì:** TV2 (`REP02`) — TV3 cung cấp phần dữ liệu, cả nhóm cung cấp phần dịch vụ.  
**Trạng thái:** Đã rà soát và đối chiếu khớp với `docs/API_CONTRACT.md`, mã nguồn triển khai và kết quả kiểm thử `E2EH`, `EXTH`, `FAILH` (`TC-05`, `TC-07`).

---

## 3.1. Nghiệp vụ chung

Hệ thống mô phỏng luồng đồng bộ nghiệp vụ đăng ký học phần từ ứng dụng nguồn **Academic** sang các dịch vụ vệ tinh (**LMS**, **Finance**, và **Notification** ở giai đoạn mở rộng 4 ứng dụng), dùng chung cho cả hai kiến trúc Point-to-Point (`ARCH=P2P`) và Hub-and-Spoke (`ARCH=HUB`):

1. **Tiếp nhận và xác thực (`Academic` — cổng `8001`):** Client gửi `POST /registrations` với `student_id`, `course_code`, `semester`. `Academic` kiểm tra hợp lệ theo danh mục riêng (`students`, `courses`, `semesters`) và chặn đăng ký trùng trên bộ ba `(student_id, course_code, semester)`.
2. **Lưu giao dịch gốc (`PENDING`):** `Academic` sinh `registration_id` và `event_id` (UUID v4), lưu bản ghi trạng thái `PENDING` vào `academic.db` bằng transaction `BEGIN IMMEDIATE` trước khi phát sự kiện `COURSE_REGISTERED`.
3. **Đồng bộ sang các ứng dụng đích:**
   - **LMS (cổng `8002`):** Ghi danh sinh viên vào lớp học phần (`status = ENROLLED`).
   - **Finance (cổng `8003`):** Tra cứu đơn giá riêng, tính học phí (VND) và phát hành hóa đơn (`status = CREATED`).
   - **Notification (cổng `8004`, khi `ENABLE_NOTIFICATION=1`):** Gửi thông báo xác nhận giả lập qua kênh `mock` (`status = SIMULATED`).
4. **Cập nhật trạng thái tích hợp:** `Academic` lưu kết quả cuối cùng (`SUCCESS`, `PARTIAL`, hoặc `FAILED`) kèm mảng `deliveries` ghi nhận trạng thái từng đích. Riêng ở chế độ `ARCH=HUB`, nếu `Integration Hub` dừng hoặc không phản hồi trong ngưỡng `8s` (`TC-05`), `Academic` ghi nhận `FAILED` (`target: "hub"`), trả HTTP `503`, và không phát sinh bản ghi mới tại các dịch vụ đích.

| Thành phần | Cổng | Vai trò nghiệp vụ | Dữ liệu SQLite riêng |
|---|:---:|---|---|
| **Academic** | `8001` | Ứng dụng nguồn; xác thực danh mục, lưu `PENDING`, gọi `p2p_client` hoặc `hub_client` | `academic.db` (`students`, `courses`, `semesters`, `registrations`) |
| **Integration Hub** | `8000` | Chỉ chạy ở `ARCH=HUB`; tiếp nhận sự kiện chuẩn, định tuyến, ánh xạ schema và ghi log tập trung (là điểm lỗi đơn — SPOF nếu dừng) | `hub_logs.db` (nhật ký điều phối) |
| **LMS** | `8002` | Ghi danh sinh viên vào lớp học | `lms.db` (`enrollments`) |
| **Finance** | `8003` | Quản lý đơn giá và tạo hóa đơn học phí | `finance.db` (`invoices`); đơn giá đọc từ seed JSON của Finance |
| **Notification** | `8004` | Gửi thông báo giả lập (bật khi `ENABLE_NOTIFICATION=1` ở cấu hình 4 app `p2p_4app`/`hub_4app`) | `notification.db` (`notifications`) |

---

## 3.2. Dữ liệu seed (tham chiếu `data/seed_data.json`)

Toàn bộ dữ liệu trong hệ thống là **100% giả lập**, tách biệt cơ sở dữ liệu SQLite theo từng dịch vụ và từng profile chạy thử (`p2p_3app`, `hub_3app`, `p2p_4app`, `hub_4app` qua `common/Set-DemoProfile.ps1`). Không dịch vụ nào được truy cập chéo tệp `.db` của dịch vụ khác.

| Thực thể | Số lượng | Ghi chú |
|---|:---:|---|
| Sinh viên | 5 (`SV001`–`SV005`) | Tên giả lập, email/người nhận dùng miền `@demo.example` |
| Học phần | 3 (`THHT01`–`THHT03`) | 3 tín chỉ (`THHT01`, `THHT02`) và 4 tín chỉ (`THHT03`) |
| Đơn giá | 6 bản ghi (3 môn × 2 kỳ `2026-1`, `2026-2`) | Chỉ `Finance` sở hữu; `500.000`–`550.000 VND`/tín chỉ |

- **Nguyên tắc tách biệt sở hữu tài chính:** `Academic` chỉ quản lý số tín chỉ (`credits`), không giữ đơn giá; `Hub` chỉ định tuyến và chuyển đổi bản tin. `Finance` độc lập tính học phí theo công thức:
  $$\text{amount} = \text{credits} \times \text{unit\_price} \quad (\text{số nguyên VND})$$
- **Ví dụ chuẩn (`TC-VALID-01`, dùng cho baseline `TC-01`/`TC-02`):** `SV001` đăng ký `THHT01` kỳ `2026-1` → `3 tín chỉ × 500.000 VND = 1.500.000 VND`.

---

## 3.3. API Contract tóm tắt (nguồn: `docs/API_CONTRACT.md`)

| Endpoint | Vai trò | Mã thành công | Mã lỗi chính |
|---|---|:---:|---|
| Academic `POST /registrations` | Tiếp nhận đăng ký, điều phối tích hợp | `201` (`SUCCESS`) / `200` (`PARTIAL`) | `422`, `409`, `502`, `503` |
| LMS `POST /enrollments` | Ghi danh lớp học phần | `201` (mới) / `200` (lặp) | `422`, `409` (`EVENT_CONFLICT`) |
| Finance `POST /invoices` | Tính học phí và tạo hóa đơn | `201` (mới) / `200` (lặp) | `422` (`PRICE_NOT_FOUND`), `409` |
| Notification `POST /notify` | Gửi thông báo giả lập (`mock`) | `201` (mới) / `200` (lặp) | `422`, `409` |
| Hub `POST /events/register` | Nhận sự kiện chuẩn từ Academic | `200` (`SUCCESS`/`PARTIAL`) | `422`, `502` (mọi đích thất bại) |

- **Đầu vào tối thiểu tại `Academic` (`POST /registrations`):** Chỉ nhận `student_id`, `course_code`, `semester`; chặn mọi trường thừa (như `credits`, `unit_price`) bằng `422 VALIDATION_ERROR`.
- **Sự kiện chuẩn `COURSE_REGISTERED`:** Gồm `event_id`, `event_type`, `registration_id`, `occurred_at` (ISO-8601 UTC) và `payload` (`student_id`, `student_name`, `course_code`, `credits`, `semester`, `notification_recipient`). Trường `notification_recipient` bắt buộc có mặt ngay từ bản baseline 3 ứng dụng để giữ hợp đồng ổn định khi mở rộng `Notification`.

---

## 3.4. Mapping schema

Mỗi dịch vụ đích dùng tên trường nghiệp vụ riêng; tầng tích hợp (`p2p_client.py` ở P2P hoặc `hub/transformers.py` ở Hub) chịu trách nhiệm chuyển đổi từ sự kiện chuẩn `COURSE_REGISTERED`:

| Trường nguồn (Academic event) | Trường đích LMS (`POST /enrollments`) | Trường đích Finance (`POST /invoices`) | Trường đích Notification (`POST /notify`) |
|---|---|---|---|
| `student_id` | `learner_code` | `payer_id` | — |
| `student_name` | `full_name` | — | — |
| `course_code` | `class_id` | `course_ref` | — |
| `credits` | — | `credits` | — |
| `semester` | `semester` | `semester` | Đưa vào `content`, không gửi trường semester riêng |
| `notification_recipient` | — | — | `recipient` |
| Nội dung từ course_code/kỳ; hằng `mock` | — | — | `content`; `channel=mock` |
| `event_id`, `registration_id` | Giữ nguyên | Giữ nguyên | Giữ nguyên |

---

## 3.5. Quy tắc tích hợp chung

- **Trạng thái tổng hợp (`integration_status`):**
  - **`SUCCESS`:** Tất cả các đích được bật đều trả kết quả hợp lệ (Hub trả `200`, Academic trả `201`).
  - **`PARTIAL`:** Có ít nhất một đích thành công và ít nhất một đích thất bại (Hub trả `200`, Academic trả `200`); lỗi ở một đích (ví dụ `Finance` dừng trong `TC-07`) không chặn và không rollback các đích còn lại.
  - **`FAILED`:** Tất cả các đích đều thất bại (`502`), hoặc `Academic` không kết nối được `Hub` ở chế độ `ARCH=HUB` (`503`, `target: "hub"` — kiểm chứng ở `TC-05`).
- **Kiểm tra phản hồi xác nhận (ACK):** Phản hồi `2xx` chỉ được tính là `SUCCESS` khi thân JSON khớp `event_id`, `registration_id`, có mã bản ghi không rỗng (`enrollment_id`, `invoice_id`, `notification_id`) và đúng trạng thái nghiệp vụ; nếu sai đánh dấu `FAILED` với mã `INVALID_RESPONSE`.
- **Chống trùng lặp (Idempotency) hai tầng:**
  - Tại `Academic` (`TC-09`): Trùng `(student_id, course_code, semester)` trả `409 REGISTRATION_EXISTS` kèm ID cũ, không phát lại sự kiện.
  - Tại dịch vụ đích (`TC-08`): Cùng `event_id` + cùng payload → `200` + bản ghi cũ (không tăng số dòng DB); cùng `event_id` khác payload hoặc trùng `registration_id` khác `event_id` → `409 EVENT_CONFLICT`.
- **Timeout và chính sách HTTP:** Timeout `2s` cho mỗi lời gọi đích (`TARGET_TIMEOUT_SECONDS`, `HUB_TARGET_TIMEOUT`); `Academic` đặt connect/read timeout `8s` cho lời gọi `Hub` (`HUB_TIMEOUT_SECONDS >= 3 * target + 1`). Đây là timeout connect/read của thư viện, không phải cận trên tuyệt đối cho toàn giao dịch. Tắt chuyển hướng (`allow_redirects=False`). Khi dịch vụ bị dừng (`Hub` hoặc `Finance`) được khởi động lại, hệ thống **không tự retry, không tự gửi bù (replay) và không tự rollback** các giao dịch đã ghi nhận trong phạm vi demo.

---

## Hình, bảng, nguồn và bằng chứng

- **Sơ đồ kiến trúc Hub đã kiểm chứng:** `docs/diagrams/arch_hub_3app_verified.svg/.png` (baseline 3 app) và `docs/diagrams/arch_hub_4app_verified.svg/.png` (mở rộng 4 app).
- **Bảng đã đưa vào chương:** Bảng thành phần ứng dụng (3.1), bảng dữ liệu seed (3.2), bảng tóm tắt API Contract (3.3), bảng mapping schema (3.4).
- **Nguồn nội bộ và bằng chứng đối chiếu:** `docs/API_CONTRACT.md`, `report/DE_CUONG_BAO_CAO.md`, `data/seed_data.json`, `data/test_cases.json`, `common/config.py`, `common/http_client.py`, `services/academic/*`, `hub/*`, `services/lms/*`, cùng bằng chứng nghiệm thu `evidence/TC-05` và `evidence/TC-07`.

# Chương 4. Triển khai hai kiến trúc và mở rộng

**Chủ trì:** TV2 (`REP02`) tổng hợp; TV1 cung cấp phần P2P (`report/contributions/p2p_implementation.md`); TV3 cung cấp Sequence Diagram (`REP03`).  
**Trạng thái:** Đã rà soát và cập nhật khớp với mã nguồn triển khai (`E2EP`/`E2EH`, `EXTP`/`EXTH`, `FAILH`), bảng diff thực tế (`docs/P2P_VS_HUB_CHANGE_DIFF.md`) và hai sơ đồ Hub đã kiểm chứng (`arch_hub_3app_verified`, `arch_hub_4app_verified`); nguồn Mermaid REP03 tại mục 4.5 đã mô tả bảy kịch bản thành công và lỗi.

---

## 4.1. Kiến trúc P2P — Baseline 3 app

Trong chế độ Point-to-Point (`ARCH=P2P`, `ENABLE_NOTIFICATION=0`), ứng dụng nguồn **Academic** (`8001`) trực tiếp điều phối toàn bộ luồng tích hợp tới hai ứng dụng đích là **LMS** (`8002`) và **Finance** (`8003`) mà không qua thành phần trung gian:

1. Client gửi `POST /registrations` tới `Academic` (`8001`).
2. `Academic` kiểm tra danh mục, sinh `registration_id` và `event_id`, lưu bản ghi `PENDING` vào `academic.db`.
3. `Academic` gọi `services/academic/p2p_client.py` để gửi HTTP tuần tự:
   - Ánh xạ sang schema LMS (`learner_code`, `full_name`, `class_id`, `semester`) → `POST http://127.0.0.1:8002/enrollments`.
   - Ánh xạ sang schema Finance (`payer_id`, `course_ref`, `credits`, `semester`) → `POST http://127.0.0.1:8003/invoices`.
4. `p2p_client.py` bắt lỗi độc lập từng đích (timeout `2s`, không retry `POST`), tổng hợp `integration_status` (`SUCCESS` / `PARTIAL` / `FAILED`) và cập nhật lại `academic.db`.

- **Mức độ gắn kết (Coupling):** Chặt — `Academic` phải đọc cấu hình địa chỉ URL của cả `LMS` và `Finance`, đồng thời chứa trực tiếp mã nguồn ánh xạ schema của từng đích.
- **Số quan hệ tích hợp (3 app):** **2** quan hệ (`Academic → LMS`, `Academic → Finance`).

*(Chi tiết triển khai `p2p_client.py` đối chiếu thêm tại `report/contributions/p2p_implementation.md` của TV1.)*

---

## 4.2. Kiến trúc P2P — Mở rộng 4 app (thêm Notification)

Sau khi đóng băng baseline 3 ứng dụng (`evidence/baseline_3app/p2p/`), nhánh P2P mở rộng sang 4 ứng dụng bằng cách triển khai dịch vụ **Notification** (`8004`, `POST /notify`) và bật `ENABLE_NOTIFICATION=1` (`EXTP`):

- **Thay đổi bắt buộc tại ứng dụng nguồn (`Academic`):**
  - Sửa `services/academic/p2p_client.py` để bổ sung hàm ánh xạ payload Notification (`recipient`, `channel=mock`, `content`, `event_id`, `registration_id`); kỳ học nằm trong `content` và thêm lời gọi HTTP thứ ba tới `Notification` (`8004`).
  - Dùng cấu hình `NOTIFICATION_URL` đã có sẵn ở baseline và bỏ chặn `ARCH=P2P` + `ENABLE_NOTIFICATION=1` trong `services/academic/app.py`.
- **Ứng dụng cũ không đổi:** `LMS` và `Finance` giữ nguyên mã nguồn.
- **Phạm vi thực nghiệm:** Hai tệp backend Academic đổi (`app.py`, `p2p_client.py`); config/event/schema chung và dịch vụ đích đã có từ baseline không đổi. Xem `docs/P2P_VS_HUB_CHANGE_DIFF.md`.
- **Số quan hệ tích hợp (4 app):** **3** quan hệ (`Academic → LMS`, `Academic → Finance`, `Academic → Notification`).

---

## 4.3. Kiến trúc Hub-and-Spoke — Baseline 3 app

Trong chế độ Hub-and-Spoke (`ARCH=HUB`, `ENABLE_NOTIFICATION=0`), **Integration Hub** (`8000`) đứng giữa làm điểm điều phối, ánh xạ và ghi nhật ký tập trung cho luồng từ **Academic** (`8001`) sang **LMS** (`8002`) và **Finance** (`8003`):

![Sơ đồ kiến trúc Hub-and-Spoke — Baseline 3 ứng dụng](../docs/diagrams/arch_hub_3app_verified.png)

1. `Academic` sau khi lưu `PENDING` gọi `services/academic/hub_client.py`, gửi **một sự kiện chuẩn (`COURSE_REGISTERED`)** duy nhất tới `POST http://127.0.0.1:8000/events/register` với timeout `HUB_TIMEOUT_SECONDS = 8s`.
2. `Integration Hub` (`hub/app.py`) kiểm tra nghiêm ngặt cấu trúc sự kiện (chặn `credits` sai kiểu, `notification_recipient` rỗng) rồi chuyển cho `hub/router.py`:
   - Đọc danh sách đích từ `hub/routes.json`.
   - Gọi `hub/transformers.py` (`map_lms_payload`, `map_finance_payload`) để chuyển đổi sang schema từng đích.
   - Gửi HTTP tuần tự tới `LMS` (`8002`) và `Finance` (`8003`) với timeout `HUB_TARGET_TIMEOUT = 2s`, kiểm tra ACK từng đích (`enrollment_id`/`ENROLLED`, `invoice_id`/`CREATED`).
   - Ghi nhật ký điều phối tập trung qua `record_delivery()` (`hub/logger.py` — `LOG01`).
3. `Hub` tổng hợp `integration_status` và trả phản hồi về `hub_client.py` (`200` cho `SUCCESS`/`PARTIAL`, `502` cho `FAILED`). `hub_client.py` xác thực ID, cấu trúc `deliveries` và trạng thái, rồi trả kết quả cho Academic; `services/academic/app.py` gọi repository lưu kết quả vào `academic.db`. Nếu không nhận được phản hồi từ Hub do lỗi kết nối/timeout, Academic trả `503` / `FAILED`.

- **Mức độ gắn kết (Coupling):** Lỏng — `Academic` chỉ biết duy nhất `HUB_URL`; `common/config.py` bỏ qua hoàn toàn địa chỉ các dịch vụ đích khi `ARCH=HUB`, và `hub_client.py` không import `p2p_client`.
- **Số quan hệ tích hợp (3 app):** **3** quan hệ (`Academic → Hub`, `Hub → LMS`, `Hub → Finance`).

---

## 4.4. Kiến trúc Hub — Mở rộng 4 app (thêm Notification)

**EXTH đã triển khai và ghép qua PR #22 ngày 03/12; `TC-04` và smoke Hub4 đã đạt.** Baseline Hub trước mở rộng được giữ tại `evidence/baseline_3app/hub/` (`78716ca`). Bản mở rộng `ae987f5` tích hợp sang 4 ứng dụng bằng cách kết nối dịch vụ **Notification** (`8004`, `POST /notify`) với `ENABLE_NOTIFICATION=1` (`EXTH`):

![Sơ đồ kiến trúc Hub-and-Spoke — Mở rộng 4 ứng dụng](../docs/diagrams/arch_hub_4app_verified.png)

- **Thay đổi tập trung tại `Integration Hub`:**
  - Bổ sung route `notification` trong `hub/routes.json`.
  - Thêm hàm ánh xạ payload Notification trong `hub/transformers.py` (sử dụng trường `notification_recipient` đã có sẵn trong sự kiện chuẩn ngay từ baseline).
  - Bổ sung quy tắc kiểm tra ACK cho `notification` (`notification_id`/`SIMULATED`) trong `hub/router.py`.
- **Ứng dụng cũ không đổi:** **`Academic` không sửa một dòng mã nguồn nào**; `LMS` và `Finance` cũng giữ nguyên.
- **Phạm vi thay đổi backend thực tế:** Sửa ba tệp `hub/router.py`, `hub/routes.json`, `hub/transformers.py`; dùng lại dịch vụ Notification (`NOT01`) đã có, không sửa code `Academic`/`LMS`/`Finance`/`Notification`. Runner, fixture và test cũng được bổ sung, được đếm riêng khỏi backend. Xem [Diff và review](../docs/P2P_VS_HUB_CHANGE_DIFF.md).
- **Hành vi lỗi đã kiểm chứng (`FAILH`):** Khi `Integration Hub` dừng (`TC-05`), `Academic` trả `503` (`integration_status = FAILED`, `target: "hub"`) và không phát sinh bản ghi mới ở các đích; khi `Finance` dừng (`TC-07`), `Hub` vẫn điều phối `LMS` và `Notification` thành công, trả `200` (`integration_status = PARTIAL`) và không tự rollback/gửi bù sau khi bật lại dịch vụ.
- **Số quan hệ tích hợp (4 app):** **4** quan hệ (`Academic → Hub`, `Hub → LMS`, `Hub → Finance`, `Hub → Notification`).

---

## 4.5. Sequence diagram — TV3/REP03

Nguồn Mermaid: [sequence_p2p_vs_hub.mmd](../docs/diagrams/sequence_p2p_vs_hub.mmd). Sơ đồ thể hiện luồng thành công P2P/Hub 3-app và 4-app, P2P Finance dừng (TC-06), Hub dừng (TC-05), Hub Finance dừng (TC-07). Các nhánh bám theo case/evidence; sơ đồ trình tự nghiệp vụ không phải benchmark.

## 4.6. So sánh phạm vi thay đổi khi mở rộng

| Thành phần | P2P: 3 → 4 app (`EXTP`) | Hub: 3 → 4 app (`EXTH`) |
|---|---|---|
| **Academic** | Cần sửa (thêm ánh xạ và lời gọi Notification) | Không đổi |
| **LMS** | Không đổi | Không đổi |
| **Finance** | Không đổi | Không đổi |
| **Integration Hub** | Không có trong kiến trúc | Cần sửa (thêm route, mapper, kiểm tra ACK) |
| **Notification trong luồng mở rộng** | Dùng lại dịch vụ NOT01 đã có | Dùng lại dịch vụ NOT01 đã có |

Bảng được đối chiếu theo patch EXTP và EXTH tại [bảng thay đổi thực tế](../docs/P2P_VS_HUB_CHANGE_DIFF.md). CMP01 đã có [đối soát dữ liệu bốn cấu hình](connection_counts.md) và TV1 review đạt; đếm quan hệ vẫn được tách khỏi kiểm chứng dữ liệu nghiệp vụ.

---

## Hình, bảng, nguồn và bằng chứng

- **Hình, bảng đã đưa vào chương:**
  - Hình 4.1 — Sơ đồ kiến trúc Hub-and-Spoke baseline 3 ứng dụng (`docs/diagrams/arch_hub_3app_verified.png`, nguồn `.svg`/`.mmd`, mục 4.3).
  - Hình 4.2 — Sơ đồ kiến trúc Hub-and-Spoke mở rộng 4 ứng dụng (`docs/diagrams/arch_hub_4app_verified.png`, nguồn `.svg`/`.mmd`, mục 4.4).
  - Bảng 4.1 — So sánh phạm vi thay đổi khi mở rộng từ 3 lên 4 ứng dụng giữa P2P và Hub (mục 4.6).
- **Nguồn nội bộ và bằng chứng đã đối chiếu:** `report/DE_CUONG_BAO_CAO.md`, `docs/API_CONTRACT.md`, `docs/P2P_VS_HUB_CHANGE_DIFF.md`, `common/config.py`, `services/academic/app.py`, `services/academic/hub_client.py`, `hub/app.py`, `hub/router.py`, `hub/transformers.py`, `services/lms/repository.py`, `evidence/TC-05`, `evidence/TC-07`.
- **Nguồn sequence diagram REP03:** [sequence_p2p_vs_hub.mmd](../docs/diagrams/sequence_p2p_vs_hub.mmd), mục 4.5; bảy hình TC-01–07 được đưa vào sau chương này trong bản dự thảo FINAL01.

### Hình: các luồng trong sequence diagram REP03

![TC-01: P2P 3-app success](images/sequence_tc-01.png)

![TC-02: Hub 3-app success](images/sequence_tc-02.png)

![TC-03: P2P 4-app success](images/sequence_tc-03.png)

![TC-04: Hub 4-app success](images/sequence_tc-04.png)

![TC-06: P2P 4-app, Finance unavailable](images/sequence_tc-06.png)

![TC-05: Hub unavailable (SPOF)](images/sequence_tc-05.png)

![TC-07: Hub 4-app, Finance unavailable](images/sequence_tc-07.png)


# Chương 5. Kiểm thử, bằng chứng và so sánh

Chủ trì: TV3 / REP03. Các case giữ metadata của lượt chạy gốc; không gộp các môi trường/commit khác nhau thành một lần chạy.

## 5.1. Môi trường và phương pháp

Sau lượt tích hợp Git ngày 04/12/2026, bản ghép đạt **282 test, 0 failed/error/skipped** trong venv mới từ requirements đã khóa; `pip check` đạt. Đây là kết quả của bản ghép hiện hành, có hai ca FAILH Hub4; xem [hồ sơ](../evidence/git_sync_20261204/README.md) và [metadata/JUnit](../evidence/git_sync_20261204/run.json). Các kết quả GUIDE01 và case dưới đây giữ nguyên số liệu của từng lượt trước đó.

Lượt GUIDE01 ngày 04/12/2026 chạy Windows, Python 3.12.6. Hồ sơ ghi nhận tạo venv mới, cài `requirements.txt` thành công và `pip check` không có dependency lỗi. Suite có **237 passed, 0 failed, 0 skipped** trong 165,75 giây; có một cảnh báo deprecation Starlette/TestClient nhưng không làm test lỗi. Hai test FAILH đạt trong 48,73 giây.

Bốn profile smoke đều đạt một test/profile: P2P 3-app 8,26 giây; Hub 3-app 10,94 giây; P2P 4-app 9,93 giây; Hub 4-app 14,07 giây. Đây là thời gian chạy test, không phải benchmark latency/tải. [Environment](../evidence/GUIDE01_validation_20261204_1918/environment.txt), [suite/JUnit](../evidence/GUIDE01_validation_20261204_1918/pytest-full.txt), [FAILH](../evidence/GUIDE01_validation_20261204_1918/failh.txt), [smoke](../evidence/GUIDE01_validation_20261204_1918/smoke-runner.txt).

DUP01/TC-08 đạt trên LMS, Finance và Notification bằng FastAPI TestClient cùng SQLite tạm: tạo mới 201; gửi cùng payload 200; hai kiểu xung đột 409; số bản ghi tăng 0→1 rồi không tăng sau replay/xung đột. Đây là kiểm tra route trong tiến trình, không phải E2E đa process/cổng mạng. [Run](../evidence/GUIDE01_validation_20261204_1918/dup01.txt).

Suite 237 test gồm unit/API/tích hợp, không phải 237 giao dịch thật. Các case TC-01–09 có provenance riêng; smoke 04/12 xác nhận bốn profile trên một môi trường, không thay reviewer hoặc cross-check từng thành viên.

## 5.2. Kết quả kiểm thử

| Ca | Kết quả ghi nhận | Ý nghĩa / giới hạn | Hồ sơ |
|---|---|---|---|
| TC-01, P2P 3-app | 201/SUCCESS; LMS ghi danh, Finance tạo hóa đơn; hai ID khớp | Baseline P2P; metadata lượt TV1 | [Case](../evidence/TC-01/case.md) |
| TC-02, Hub 3-app | 201/SUCCESS; Hub ghi 2 delivery tới LMS/Finance | Baseline Hub; metadata lượt TV2 | [Case](../evidence/TC-02/case.md) |
| TC-03, P2P 4-app | Notification SIMULATED; ba đích được gọi | Mở rộng P2P, có snapshot/diff | [Case](../evidence/TC-03/case.md) |
| TC-04, Hub 4-app | 201/SUCCESS; ba đích SUCCESS, Notification SIMULATED | Mở rộng Hub; smoke lại trong GUIDE01 | [Case/diff](../evidence/TC-04/case.md) |
| TC-05, Hub dừng | 503/FAILED sau 2,2 giây; đích còn health nhưng không có ghi mới; Hub chạy lại không gửi bù | SPOF của luồng Hub đã thử; đích không bị dừng | [Case](../evidence/TC-05/case.md), [response](../evidence/TC-05/response.json), [after](../evidence/TC-05/after.json) |
| TC-06, Finance dừng P2P 4-app | 200/PARTIAL; LMS/Notification có bản ghi, Finance không có hóa đơn; không gửi bù | Lỗi một đích không ngăn thử đích khác | [Case](../evidence/TC-06/case.md) |
| TC-07, Finance dừng Hub 4-app | 200/PARTIAL; LMS/Notification SUCCESS, Finance TIMEOUT/FAILED; Hub ghi 3 delivery; không rollback/gửi bù | Hub tiếp tục route đích độc lập | [Case](../evidence/TC-07/case.md), [logs](../evidence/TC-07/logs.txt), [after](../evidence/TC-07/after.json) |
| TC-08, DUP01 | Ba API đích 201 → 200 → 409; count không tăng do lặp/xung đột | Idempotency destination, không phải E2E đa process | [Run](../evidence/TC-08/run.json) |
| TC-09, sai/trùng | P2P và Hub chặn validation/trùng theo contract; đích không tăng dữ liệu | Baseline 3-app | [P2P](../evidence/TC-09/p2p/case.md), [Hub](../evidence/TC-09/hub/case.md) |

Commit, thời gian, môi trường và người chạy là metadata từng case, không suy ra từ phân công/reviewer.

## 5.3. Đối soát dữ liệu

Academic tạo `event_id` và `registration_id`. Dùng hai ID để lọc Academic `GET /registrations`, LMS `GET /enrollments`, Finance `GET /invoices`, Notification `GET /notifications`; Hub dùng `GET /logs?event_id=...`. Lượt Hub 4-app GUIDE01 có một dòng matching ở mỗi ứng dụng, ba đích SUCCESS và Notification SIMULATED. Response ở [manual-demo.json](../evidence/GUIDE01_validation_20261204_1918/manual-demo.json). Snapshot TC-05/07 thể hiện dịch vụ nào lưu dữ liệu sau lỗi. GET đối soát là thao tác đọc, không phải quan hệ nghiệp vụ. Cần đọc `integration_status` cùng HTTP status; PARTIAL không có nghĩa mọi đích đã hoàn tất.

## 5.4. Quan hệ tích hợp và số POST

Một **quan hệ** là cạnh gọi nghiệp vụ giữa hai ứng dụng. Một **POST nghiệp vụ** là một lần gửi trên cạnh trong một đăng ký thành công. Bảng không phải tổng request của test run; loại trừ client→Academic, health, GET đối soát, reset/runner và TCP.

| Cấu hình | Quan hệ P2P | Quan hệ Hub | POST nội bộ P2P | POST nội bộ Hub |
|---|---:|---:|---:|---:|
| 3-app | 2 | 3 | 2 | 3 |
| 4-app | 3 | 4 | 3 | 4 |

P2P 3-app: Academic→LMS, Academic→Finance. Hub 3-app: Academic→Hub, Hub→LMS, Hub→Finance. Bật Notification thêm Academic→Notification ở P2P và Hub→Notification ở Hub. Client/route và TC-01–04 là nguồn đối chiếu; xem [bảng phân rã](connection_counts.md).

Hub `GET /logs` ghi downstream deliveries: 2 ở 3-app, 3 ở 4-app. Nó không ghi POST Academic→Hub, dù đó vẫn là một POST nghiệp vụ và một quan hệ. Ca lỗi tính lần gọi đã thử; demo không retry tự động. Không suy tổng HTTP request của test từ delivery log.

## 5.5. Mở rộng Notification

| Kiến trúc | Thay đổi trong demo | Ứng dụng cũ cần sửa | Bằng chứng |
|---|---|---|---|
| P2P 3→4 | Academic thêm mapping/lời gọi Notification; dùng lại dịch vụ NOT01 có từ baseline | Academic | [Diff](../docs/P2P_VS_HUB_CHANGE_DIFF.md), [TC-03](../evidence/TC-03/case.md) |
| Hub 3→4 | Hub thêm route, mapper, ACK; dùng lại dịch vụ NOT01 có từ baseline | Hub; Academic/LMS/Finance giữ nguyên nghiệp vụ | [Diff](../evidence/TC-04/diff_hub.txt), [TC-04](../evidence/TC-04/case.md) |

Đây là diff của repo demo, không khẳng định mọi triển khai cần chính xác số file như vậy.

## 5.6. Phân tích lỗi

**TC-05 — Hub dừng:** Academic lưu đăng ký FAILED; gửi Hub gặp CONNECTION_ERROR và trả 503. LMS, Finance, Notification vẫn health 200 nhưng không có dòng mới. Sau khi Hub chạy lại, không có dữ liệu mới cho event; không tự replay. Kết luận SPOF chỉ áp dụng cho luồng Hub đã kiểm tra.

**TC-06 — Finance dừng trong P2P:** Academic vẫn thử các lời gọi độc lập. LMS và Notification thành công, Finance lỗi; trạng thái PARTIAL. Dữ liệu thành công không rollback, Finance không được tự gửi bù.

**TC-07 — Finance dừng trong Hub:** Hub ghi LMS SUCCESS, Finance FAILED/TIMEOUT, Notification SUCCESS; Academic trả 200/PARTIAL. Khi Finance chạy lại, không có hóa đơn cho event, không tự phát lại. PARTIAL nghĩa là một phần đích thành công, không khẳng định học phí hoàn tất.

## 5.7. Giới hạn

2,2 giây ở TC-05 và timeout khoảng 2 giây của Finance ở TC-07 là số đo riêng của các case/môi trường đó. Suite/smoke time không phải latency một request; chưa có benchmark để kết luận throughput/tải. OPT01 không được báo cáo như kết quả.

GUIDE01 đã có lượt cài sạch và chạy bốn profile trong một môi trường Windows ngày 04/12. Chưa chứng minh ba thành viên tự chạy trên ba máy; cross-check toàn nhóm cần checklist riêng. [Environment](../evidence/GUIDE01_validation_20261204_1918/environment.txt), [smoke](../evidence/GUIDE01_validation_20261204_1918/smoke-runner.txt).

# Chương 6. Kết luận, hạn chế, hướng cải tiến và AI

Chủ trì: TV3 / REP03. Kết luận chỉ áp dụng cho demo và các case dẫn tại [Chương 5](chapters/05_kiem_thu_so_sanh.md).

## 6.1. Kết luận

Trong luồng có một nguồn Academic, P2P có 2 quan hệ ở baseline ba app và 3 khi thêm Notification; Hub có 3 và 4. Số POST nghiệp vụ nội bộ trong một giao dịch thành công cũng lần lượt là 2/3/3/4, không phải tổng HTTP request của test run. Hub log chỉ ghi lần Hub gọi đích, không chứa POST Academic→Hub.

Cả hai kiến trúc có luồng thành công và phần mở rộng được kiểm tra. P2P đặt mapping/địa chỉ đích ở client Academic; Hub nhận event chuẩn rồi route/map tới LMS, Finance, Notification. Academic chỉ gọi Hub, còn route tập trung ở Hub. Diff demo cho thấy thêm Notification sửa client Academic trong P2P, sửa route/mapper Hub trong Hub; cả hai dùng lại dịch vụ NOT01 đã có ở baseline.

TC-05 xác nhận Hub là điểm lỗi đơn của luồng Hub đã thử: Hub dừng thì Academic trả 503/FAILED, đích không có dữ liệu mới, không tự replay. TC-06/07 cho thấy khi Finance lỗi, đích còn lại vẫn được thử; trạng thái PARTIAL được lưu và không tự rollback/gửi bù. Suite 237 test và bốn smoke profile thuộc lượt một môi trường ngày 04/12/2026, không phải benchmark hoặc cross-check ba thành viên.

Bản ghép Git sau đó đạt 282 test trong venv mới; kết quả này được ghi riêng tại [hồ sơ tích hợp](../evidence/git_sync_20261204/README.md), không cộng với 237 test GUIDE01 hoặc 280 test TV1 trước ghép.

## 6.2. Hạn chế

- **HTTP đồng bộ:** Các lời gọi nghiệp vụ chạy tuần tự; timeout có thể kéo dài phản hồi. Chưa benchmark để định lượng.
- **Hub đơn lẻ:** Không có dự phòng, load balancing hay failover; TC-05 cho thấy ảnh hưởng trong cấu hình đã thử.
- **Không tự phục hồi:** PARTIAL/FAILED được lưu để quan sát; demo không retry, replay hay rollback khi dịch vụ phục hồi.
- **Dữ liệu nhỏ, giả lập:** Seed có 5 sinh viên, 3 học phần, giá minh họa; không đại diện dữ liệu/tải thật.
- **Lưu trữ cục bộ:** Service dùng SQLite và runtime riêng; không phải kho production, sao lưu hay thiết kế vận hành nhiều máy. Giữ dữ liệu sau restart phụ thuộc đường dẫn DB/runtime.
- **Bảo mật:** Demo không có xác thực/phân quyền; chỉ dùng dữ liệu giả lập trong môi trường thử nghiệm.
- **Notification:** Chỉ ghi SIMULATED, không gửi email/SMS.
- **Tái lập nhiều máy:** GUIDE01 xác nhận một lượt cài sạch/bốn profile trên một môi trường; chưa xác nhận đủ ba thành viên tự chạy.

## 6.3. Hướng cải tiến

Đây là đề xuất, chưa phải chức năng đã triển khai.

| Hướng | Khi cần | Hướng kỹ thuật |
|---|---|---|
| Retry/replay có kiểm soát | Cần xử lý lại sau timeout | Outbox/hàng đợi, backoff, giới hạn retry, giữ ID/idempotency |
| Bất đồng bộ | Cần tách thời gian sống hoặc giảm chờ | Message broker, consumer idempotent |
| Giảm SPOF Hub | Cần tính sẵn sàng cao hơn | Nhiều Hub, load balancer, health/readiness, lưu trạng thái phù hợp |
| Quan sát xuyên dịch vụ | Cần lần lỗi/latency theo event | Correlation ID, structured logging, distributed tracing |
| Bảo vệ API | Có người dùng/dữ liệu thật | Authentication, authorization, TLS, quản lý secret |
| Đánh giá hiệu năng | Cần so sánh tải | Benchmark có tải, nhiều lượt, percentile latency và cấu hình máy ghi rõ |

## 6.4. Khai báo công cụ AI

| Công cụ | Mục đích sử dụng thực tế | Ghi chú |
|---|---|---|
| OpenAI Codex (mô hình GPT-6) | Hỗ trợ đọc code/evidence, tổng hợp kết quả có sẵn, soạn chương 5–6 và sequence diagram cho REP03 | Không tạo ID, số đo hay kết quả test; tác giả cần kiểm tra lại với evidence gốc |

Thành viên phụ trách cần đọc, sửa và chịu trách nhiệm với nội dung AI hỗ trợ trước khi nộp. Số liệu lấy từ artifact kiểm thử trong repo.

# Tài liệu tham khảo

[1] IBM, *What is enterprise application integration?*, đối chiếu lại 02/12/2026: https://www.ibm.com/think/topics/enterprise-application-integration. Sử dụng cho bối cảnh EAI; các quy tắc đăng ký và phạm vi demo do nhóm xác định tại [API contract](../docs/API_CONTRACT.md) và [phân tích yêu cầu](../docs/PHAN_TICH_YEU_CAU_CHU_DE_5.md).
[2] Gregor Hohpe và Bobby Woolf, *Message Translator*, Enterprise Integration Patterns, đối chiếu lại 02/12/2026: https://www.enterpriseintegrationpatterns.com/patterns/messaging/MessageTranslator.html.
[3] Gregor Hohpe và Bobby Woolf, *Message Router*, Enterprise Integration Patterns, đối chiếu lại 02/12/2026: https://www.enterpriseintegrationpatterns.com/patterns/messaging/MessageRouter.html.
[4] Gregor Hohpe và Bobby Woolf, *Message Broker*, Enterprise Integration Patterns, đối chiếu lại 02/12/2026: https://www.enterpriseintegrationpatterns.com/patterns/messaging/MessageBroker.html.

# Phụ lục A. Payload minh họa

Payload sau là dữ liệu giả lập dùng để giải thích schema, không phải response mới của một lượt test.

```json
{
  "event_id": "b8d781a7-1000-4000-8000-000000000001",
  "event_type": "COURSE_REGISTERED",
  "registration_id": "b8d781a7-2000-4000-8000-000000000001",
  "occurred_at": "2026-12-03T09:00:00+07:00",
  "payload": {
    "student_id": "SV001",
    "student_name": "Sinh viên giả lập 01",
    "course_code": "THHT01",
    "credits": 3,
    "semester": "2026-1",
    "notification_recipient": "sv01@demo.example"
  }
}
```

# Phụ lục B. Lệnh tái lập

Từ PowerShell tại thư mục gốc repo, dùng Python 3.12 và thiết lập UTF-8 nếu đường dẫn có dấu:

```powershell
$env:PYTHONIOENCODING = 'utf-8'
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe scripts\run_scenarios.py --profile p2p_3app
.\.venv\Scripts\python.exe scripts\run_scenarios.py --profile hub_3app
.\.venv\Scripts\python.exe scripts\run_scenarios.py --profile p2p_4app
.\.venv\Scripts\python.exe scripts\run_scenarios.py --profile hub_4app
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe scripts\run_dup01.py
.\.venv\Scripts\python.exe -m pytest -q tests\test_e2e_hub_failh.py
```

Các lệnh trên nêu quy trình đã chạy trong các lượt có dẫn chứng; chúng không khẳng định người đọc đã chạy thành công trên máy của mình.

# Phụ lục C. Bằng chứng và giới hạn nghiệm thu

- Bản ghép: 282 test, không lỗi/bỏ qua, venv mới và pip check đạt: [run.json](../evidence/git_sync_20261204/run.json).
- GUIDE01 trên Windows/Python 3.12.6: 237 test, bốn smoke, DUP01 và hai test FAILH: [evidence](../evidence/GUIDE01_validation_20261204_1918/).
- Đối soát CMP01 bốn cấu hình: [bảng và nguồn](connection_counts.md).
- M05 chưa được xác nhận trên ba thành viên/máy; bản này phải được TV1 rà soát trước khi phát hành.

Nguồn diagram: [Mermaid sequence](../docs/diagrams/sequence_p2p_vs_hub.mmd).
