# Chương 2. EAI, hai kiến trúc và tiêu chí so sánh

> Phần TV1 đã chốt kỹ thuật ngày 02/12; không cần ký hình thức. Hub4/EXTH đã kiểm chứng sau PR #22; CMP01 đã được review qua bốn cấu hình ngày 03/12. Xem [quyết định](../../docs/CHOT_KY_THUAT_TV1.md).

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

Chương 5 sử dụng dữ liệu từ các ca thực tế. [Bàn giao TV1 đến 06/12](../../docs/TV1_DEN_0612.md) và [đối chiếu hai baseline](../../evidence/tv1_until_0612_20261202/baseline_compare.json) ghi các kết quả tương ứng; EXTH/CMP01 bốn app có bằng chứng tại [bảng đối soát](../connection_counts.md). Bản ghép hiện là dự thảo FINAL01; cần hoàn tất M05 và review trước khi phát hành bản cuối. Không dùng số mũi tên để kết luận kiến trúc nhanh/chậm.

## Tài liệu tham khảo

[1] IBM, *What is enterprise application integration?*, đối chiếu lại 02/12/2026: https://www.ibm.com/think/topics/enterprise-application-integration.

[2] Gregor Hohpe và Bobby Woolf, *Message Translator*, Enterprise Integration Patterns, đối chiếu lại 02/12/2026: https://www.enterpriseintegrationpatterns.com/patterns/messaging/MessageTranslator.html.

[3] Gregor Hohpe và Bobby Woolf, *Message Router*, Enterprise Integration Patterns, đối chiếu lại 02/12/2026: https://www.enterpriseintegrationpatterns.com/patterns/messaging/MessageRouter.html.

[4] Gregor Hohpe và Bobby Woolf, *Message Broker*, Enterprise Integration Patterns, đối chiếu lại 02/12/2026: https://www.enterpriseintegrationpatterns.com/patterns/messaging/MessageBroker.html.

## Liên kết bằng chứng P2P đã thực hiện

Ngày 01/12/2026, TV1 đã lưu baseline ba app trước và bản mở rộng bốn app sau. TC-03 có ba kết quả thành công, thông báo mock đúng người nhận; TC-06 có Finance lỗi, LMS/Notification vẫn thành công và hóa đơn không tự xuất hiện sau khôi phục. Đây là dữ liệu P2P, chưa thay đối chiếu Hub/CMP01 hoặc review. [Nguồn trước](../../evidence/baseline_3app/p2p/20261201_tv1/run.json), [nguồn sau](../../evidence/p2p_extension/20261201_tv1/run.json), [bảng thay đổi](../../docs/P2P_VS_HUB_CHANGE_DIFF.md).

Hai quan hệ P2P trước mở rộng và ba quan hệ sau khớp mô hình một nguồn N−1. Không dùng số này làm kết quả thực nghiệm của mạng đủ cặp hoặc chứng minh Hub nhanh/chậm. Các giới hạn không rollback, không tự gửi bù và chưa kiểm chứng ba máy vẫn giữ nguyên.
