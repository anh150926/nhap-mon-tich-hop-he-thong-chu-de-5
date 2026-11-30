# Ma trận kiểm thử và bằng chứng — dự thảo

Chưa có kết quả chạy thực tế. Mọi kết quả dưới đây là **kỳ vọng**, không phải ca đã đạt. Mỗi người viết test phần mình; TV3 cung cấp fixture/khung chạy và tổng hợp, không làm thay toàn bộ kiểm thử.

## 1. Ma trận truy vết

| Mã | Cấu hình/tình huống | Chủ trì / việc | Kết quả kỳ vọng | Bằng chứng |
|---|---|---|---|---|
| TC-01 | P2P, Notification tắt; đăng ký hợp lệ | TV1 / E2EP | Academic 201/SUCCESS; một đăng ký, một ghi danh, một hóa đơn; Finance tính đúng tiền; 2 quan hệ gọi | `evidence/TC-01/`: input, response, log cùng ID và GET dữ liệu |
| TC-02 | Hub, Notification tắt; cùng nghiệp vụ TC-01 | TV2 / E2EH | 201/SUCCESS ở Academic; Hub có hai kết quả đích; dữ liệu nghiệp vụ tương đương P2P; 3 quan hệ gọi | `evidence/TC-02/`: response Academic/Hub, payload trước/sau mapping và log |
| TC-03 | Mở rộng P2P từ baseline đã lưu | TV1 / EXTP | Có thêm một Notification SIMULATED; 3 quan hệ gọi; xác định tệp/hàm/config đổi | `evidence/TC-03/`: baseline, diff, response và thông báo |
| TC-04 | Mở rộng Hub từ baseline đã lưu | TV2 / EXTH | Có Notification; 4 quan hệ gọi; kiểm tra thực tế Academic/LMS/Finance có đổi hay không | `evidence/TC-04/`: baseline/diff cả code và config; log ba đích |
| TC-05 | ARCH=HUB, bật Notification; dừng Hub | TV2 / FAILH | Academic trả 503/FAILED trong ngân sách timeout; các đích còn health nhưng không có bản ghi mới; Academic có thể đã lưu yêu cầu | `evidence/TC-05/`: cấu hình, health, response, dữ liệu trước/sau và log Academic |
| TC-06 | P2P bốn app, dừng Finance | TV1 / FAILP | 200/PARTIAL; LMS/Notification vẫn được thử và thành công; Finance lỗi; không tự rollback hay báo hoàn tất toàn luồng | `evidence/TC-06/`: health, response từng đích, log và dữ liệu |
| TC-07 | Hub bốn app, dừng Finance | TV2 / FAILH | 200/PARTIAL ở Academic; log Hub thấy LMS/Notification thành công và Finance lỗi; đối chiếu chính sách với TC-06 | `evidence/TC-07/`: response, Hub logs và dữ liệu |
| TC-08 | Gửi cùng event hai lần tới từng đích; sau đó đổi payload nhưng giữ ID | TV3 / DUP01 | 201 lần đầu, 200/bản ghi cũ lần sau; số bản ghi không tăng; payload xung đột trả 409 | `evidence/TC-08/`: ba request/response và số bản ghi theo từng đích |
| TC-09 | Hai kiến trúc: input sai và đăng ký trùng nghiệp vụ | TV1 phía P2P, TV2 phía Hub / E2EP, E2EH | Sai dữ liệu 422, không phát sinh dữ liệu đích; đăng ký trùng 409, không phát lại sự kiện; giữ số bản ghi cũ | `evidence/TC-09/p2p/`, `hub/`: response và đối soát |
| TC-10 | Cài sạch/chạy chéo theo README | ALL / M05; TV3 tổng hợp | Mỗi người chạy được hai kiến trúc, mở rộng và một lỗi; ghi đúng môi trường/số máy thực tế | `evidence/TC-10/`: checklist từng người, lệnh và lỗi/sửa lỗi |

TC-01/02 chứng minh trao đổi dữ liệu thật và cùng nghiệp vụ; TC-03/04 chứng minh mở rộng/phạm vi thay đổi; TC-05 chứng minh ảnh hưởng Hub dừng theo đề. TC-06–09 là kiểm thử bổ sung do nhóm chọn để giải thích chính sách lỗi và dữ liệu. TC-10 kiểm tra khả năng chạy lại và hiểu toàn bộ demo.

## 2. Quy trình chung mỗi ca

1. Ghi ARCH, ENABLE_NOTIFICATION, phiên bản/snapshot mã, Python/dependencies và thời điểm chạy.
2. Dừng tiến trình từ ca trước; reset riêng dữ liệu demo đúng đường dẫn; khởi động và đợi health. Không xóa dữ liệu ngoài phạm vi demo.
3. Dùng input và ID mới cho từng ca; cùng ID chỉ ở bước cố ý kiểm tra nhận lặp.
4. Lưu dữ liệu trước khi gửi; thực hiện thao tác kể cả dừng đúng service ở ca lỗi.
5. Lưu request, response (HTTP lẫn nội dung), log liên kết ID và GET dữ liệu sau khi chạy; assertion theo contract.
6. Khôi phục/dừng tiến trình và ghi kết quả thực tế: Đạt/Không đạt/Chưa chạy, lỗi quan sát, người kiểm tra.

Các ca làm thay đổi trạng thái tiến trình/cổng phải chạy tuần tự hoặc có cổng/thư mục dữ liệu riêng. Không chạy song song các ca lỗi trên cùng cụm.

## 3. Bằng chứng tối thiểu và mẫu ghi kết quả

Mỗi thư mục ca nên có `case.md` (cấu hình, bước, kỳ vọng, kết quả thật, nhận xét), `request.json`, `response.json`, `logs.txt`, `before.json`, `after.json`. Có thể thêm ảnh Postman/terminal để minh họa; ảnh không thay cho dữ liệu đối soát. Không yêu cầu mỗi tệp có mặt nếu ca không phát sinh loại bằng chứng đó, nhưng phải ghi lý do.

| Mã ca | Phiên bản/cấu hình | Kết quả thật | Nhận xét sai khác | Người chạy / review | Link bằng chứng |
|---|---|---|---|---|---|
| Điền sau khi chạy | — | Chưa chạy | — | — | — |

Không điền trước “Đạt”, thời gian đo hoặc số bản ghi như kết quả thực nghiệm. Các số 2/3 và 3/4 là kỳ vọng từ thiết kế, phải xác nhận lại với quan hệ thật triển khai.

## 4. Kiểm chứng mở rộng và đếm

Lưu baseline trước EXTP/EXTH. Nếu không có commit thích hợp, dùng snapshot; không tạo commit/tag chỉ để hoàn thiện tài liệu khi chưa được yêu cầu. Bảng diff tách: dịch vụ Notification mới, code tích hợp đổi, cấu hình đổi và ứng dụng cũ phải sửa. Đếm dòng chỉ là thông tin bổ sung, không thay phân tích trách nhiệm/thành phần.

Đối soát qua API bằng event_id/registration_id; không để Hub đọc thẳng DB đích. Đếm số quan hệ gọi đã triển khai tách khỏi số request cho một nghiệp vụ; loại Postman, health, GET kiểm tra, response và kết nối TCP khỏi khái niệm quan hệ tích hợp. Hai kiến trúc dùng cùng dữ liệu/chính sách timeout, không tự retry.

## 5. Điều kiện nghiệm thu cuối

Các ca cốt lõi TC-01–05 và sản phẩm đề yêu cầu phải có bằng chứng. Các ca bổ sung đã cam kết trong kế hoạch cần thực hiện hoặc ghi rõ điều chỉnh phạm vi được nhóm xác nhận. Không còn lỗi chặn luồng chính/cài đặt; sơ đồ, code, README, báo cáo và số liệu khớp nhau. OPT01 đo latency không chặn nghiệm thu và không thay bất kỳ ca bắt buộc nào.

## 6. Thứ tự phụ thuộc và kiểm thử song song

TV1 có thể viết E2EP và TV2 viết E2EH khi contract/khung fixture đủ; phần chạy/chốt phải đợi dịch vụ thật như các đầu vào nghiệm thu trong kế hoạch. Mỗi baseline lưu ở nhánh tương ứng ngay khi ca cơ bản đã được reviewer xác nhận. TC-03 chỉ chờ baseline P2P và Notification; TC-04 chỉ chờ baseline Hub và Notification, không chờ mốc tổng hợp M03.

TC-06 được chạy khi P2P bốn app đạt; TC-05/07 khi Hub bốn app đạt, không chờ M04. Nếu các ca tắt service chạy đồng thời, phải dùng cụm/cổng/DB tách biệt; dùng chung cụm thì chạy lần lượt. Một người không được tính đồng thời vào hai ca. Khi trễ, chuyển sang viết assertion/chuẩn bị evidence nhưng không ghi Đạt khi chưa có kết quả thật.

Các test trong `tests/test_plan_schedule.py` chỉ xác minh mô hình lịch/giới hạn nguồn lực, không thay unit/E2E của demo. Báo cáo `plan/SCHEDULE_ANALYSIS.md` là giả định quản lý tiến độ, không phải bằng chứng TC-01–10 đã chạy.

## 7. Tệp khung hiện tại

Đã tạo các test nghiệp vụ và conftest theo tên trong kế hoạch; chúng mới có TODO, chưa có assertion/fixture. Chỉ test_plan_schedule.py hiện có 7 ca cho mô hình lịch. Các case.md dưới evidence đều Chưa chạy; TC-09 chia p2p/hub, TC-10 chia TV1/TV2/TV3. check_structure.py chỉ xác minh tồn tại/cú pháp, không xác nhận TC-01–10 đã đạt.
