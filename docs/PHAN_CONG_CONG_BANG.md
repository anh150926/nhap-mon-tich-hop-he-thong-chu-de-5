# Phân công theo công sức, review và trách nhiệm bàn giao

## 1. Nguyên tắc

Nhóm có TV1 (nhóm trưởng), TV2 và TV3. Phân bổ theo giờ chủ trì, review chéo, việc chung, độ phức tạp và phụ thuộc; TV1 nhỉnh khoảng 5% về công sức và chủ trì thiết kế chung, không buộc số dòng bằng nhau. Mỗi người có code, tích hợp, kiểm thử, review và tài liệu, đồng thời giải thích được toàn bộ demo.

Số giờ lấy từ sheet TongHopPhanCong của `plan/IMPLEMENTATION_PLAN.xlsx`. Giờ chuẩn bị là phần nằm trong giờ chủ trì; không cộng lặp. Giờ review tính cho người review. Dòng ALL là giờ cho từng người; P2 tách khỏi phạm vi cơ sở. Đây là ước lượng chưa phải giờ đã làm; rà tải ngắn mỗi ngày và ở M03 để điều chỉnh việc còn lại.

TV1 (nhóm trưởng) chủ trì thêm API01 để chịu trách nhiệm contract và thiết kế tích hợp chung. TV2 nhận review ACA01 (0,75 giờ), CLI01 (0,25 giờ) và REP03 (0,5 giờ). ACA01 thêm 0,25 giờ review để đối chiếu contract do TV1 thiết kế với validation, ID và trạng thái Academic. Tổng TV1 là 31,25 giờ, TV2 và TV3 cùng 29,75 giờ; nhóm trưởng nhỉnh khoảng 5,04% so với từng bạn. Tổng nhóm là 90,75 người-giờ, tăng 0,25 giờ review; phạm vi tính năng giữ nguyên.

| Thành viên | Giờ chủ trì | Giờ review | Giờ việc chung | Tổng giờ cơ sở |
|---|---:|---:|---:|---:|
| TV1 — nhóm trưởng | 24,5 | 3 | 3,75 | 31,25 |
| TV2 | 21 | 5 | 3,75 | 29,75 |
| TV3 | 23 | 3 | 3,75 | 29,75 |

API01 gồm thống nhất payload, ID, trạng thái lỗi và interface logger; giúp TV1 nắm thiết kế xuyên hai kiến trúc. TV2 vẫn chủ trì Hub/router/mapper và TV3 vẫn chủ trì Finance/chống lặp/đối soát. Review có sản phẩm kiểm tra cụ thể và được tính vào tổng giờ.

## 2. Quyền sở hữu

| Mảng | TV1 | TV2 | TV3 |
|---|---|---|---|
| Thiết kế/khởi tạo | Chủ trì API contract; xác minh đăng ký/repo; config và HTTP client | Xác nhận contract phía Hub/LMS ở M01; chốt môi trường sau chạy thật | Seed, ma trận test, đề cương, khung Postman |
| Ứng dụng | Academic và quy tắc đăng ký | LMS | Finance tính học phí; Notification giả lập |
| Tích hợp | P2P client; Academic Hub client; mở rộng P2P | Hub API/router/mapper/routes; mở rộng Hub | Hub logger; runner/fixture và đối soát |
| Kiểm thử | Academic/client; P2P, mở rộng, Finance lỗi và validation phía P2P | LMS/Hub/mapper; Hub, mở rộng, SPOF, Finance lỗi và validation phía Hub | Finance/Notification/logger; nhận lặp; khung chạy và tổng hợp |
| Tài liệu | Sơ đồ P2P, chương 1–2 và nội dung P2P chương 4 | Sơ đồ Hub, chương 3–4, câu hỏi bảo vệ | Sequence, chương 5–6; README và ghép báo cáo |
| Chốt nộp | Đóng gói, chạy bản giải nén và nộp khi nhóm chốt | Review theo cột phụ trách; kiểm tra môi trường | Review theo cột phụ trách; tổng hợp evidence |

Mỗi việc có một reviewer chính khác người chủ trì, ghi trong kế hoạch. Review được tính thành công sức riêng. TV3 chỉ cung cấp khung E2E, TV1/TV2 viết ca test của nhánh mình. README do TV3 ghép nhưng từng chủ module phải cung cấp lệnh/response thật.

## 3. Ranh giới tệp

- TV1: `docs/API_CONTRACT.md`, ví dụ JSON trong `data/examples/`, `services/academic/`, `common/`, `tests/test_e2e_p2p.py`.
- TV2: `services/lms/`, `hub/app.py`, `router.py`, `routes.json`, `transformers.py`, `tests/test_e2e_hub.py`.
- TV3: `services/finance/`, `services/notification/`, `hub/logger.py`, script, fixture dùng chung, test nhận lặp và bản báo cáo ghép.
- TV1 chủ trì API01 và ghi contract; TV2/TV3 xác nhận interface logger ở M01, TV3 review API01 chính thức. Reviewer có thể thay theo phân công trong bảng, nhưng thay contract phải được các bên dùng xác nhận.
- Mỗi tệp có một người chịu trách nhiệm. Khi hỗ trợ, chia phần độc lập và xác nhận bàn giao trước; không để ba người cùng sửa một file app/báo cáo tổng.

## 4. Làm song song và nhận bàn giao

Giai đoạn chỉ nhóm việc, không ép thứ tự toàn nhóm. Contract đủ thì các service/client/mapper/logger có thể làm theo đầu vào ghi ở từng dòng. Việc cần stub được phép phát triển với stub nhưng chưa được dùng mock làm bằng chứng E2E.

E2EP và E2EH nghiệm thu/lưu baseline riêng trước khi mở rộng. EXTP không chờ nhánh Hub; EXTH không chờ nhánh P2P. M03 chỉ tổng hợp. Ca lỗi mỗi nhánh chạy khi nhánh đó đủ đầu vào, không chờ M04. M02/M03/M04/M05 có checklist từng người; chỉ M01/M06 cần buổi chung theo giả định mô phỏng.

Việc cùng người phải xếp thời gian riêng. Test tắt dịch vụ chỉ chạy song song khi có cụm/cổng/DB riêng; nếu chung một cụm thì chạy lần lượt. Nhóm ưu tiên sử dụng khoảng chờ để review, chuẩn bị test/tài liệu hoặc làm việc độc lập, không tạo thêm việc đang dở không kiểm soát.

## 5. Review, xong sớm và xử lý chậm

Hoàn thành khi đủ sản phẩm, điều kiện nghiệm thu, bằng chứng và reviewer xác nhận. Điền ngày thực tế, giữ ngày mục tiêu để đối chiếu. Xong sớm thì bàn giao ngay để người nhận kéo việc phụ thuộc lên khi còn khả dụng.

Nếu nguy cơ trễ: ghi phần còn lại, ngày dự báo, lý do và các mã bị chặn trong Ghi chú; báo trong ngày. Nhánh độc lập tiếp tục. P1 đang chặn mốc được tạm nâng P0 có lý do; người rảnh hỗ trợ review/test hoặc nhận phần độc lập được thống nhất. Không tự dời toàn bộ lịch, đổi contract ngầm hoặc đánh dấu xong trước bằng chứng.

Người chủ trì sửa lỗi module mình; reviewer kiểm tra lại các ca bị ảnh hưởng. OPT01 bỏ trước khi chậm; không cắt yêu cầu đề, bước kiểm thử bắt buộc hay chạy bản giải nén. Không thêm HA/broker hoặc tính năng thương mại chỉ để chia đều việc.

## 6. Chạy chéo và chốt nộp

Mục tiêu GUIDE01 ngày 05/12, cài sạch M05 ngày 06/12, chốt báo cáo/gói và tập bảo vệ ngày 07/12; 08/12 là dự phòng/nộp theo hạn xác nhận. Các ngày là mục tiêu kế hoạch, có thể làm sớm; dự báo hiện tại xem [phân tích lịch](../plan/SCHEDULE_ANALYSIS.md), không coi snapshot mô phỏng là tiến độ đã xảy ra.

Mỗi người phải chạy được hai kiến trúc, mở rộng và ít nhất một tình huống lỗi trên môi trường mình; ghi đúng số máy và kết quả. Khi tập bảo vệ, giải thích phần của hai bạn, số kết nối, mapping và trạng thái dữ liệu khi Finance/Hub dừng.

Quy tắc chi tiết: [DIEU_PHOI_CONG_VIEC.md](DIEU_PHOI_CONG_VIEC.md). Cập nhật tài liệu không tự xác nhận công việc đã xong; giữ trạng thái ADM01 đến khi có bằng chứng thực tế. Không tự commit, tag, push hoặc nộp bài trong lần chỉnh tài liệu này.

## 7. Bản đồ tệp để triển khai

Đã dựng file khung theo vai trò ở [CAU_TRUC_DU_AN.md](CAU_TRUC_DU_AN.md); từng người bắt đầu theo [HUONG_DAN_BAT_DAU.md](HUONG_DAN_BAT_DAU.md). Khung chapter và contributions giúp tránh cùng sửa báo cáo tổng. Tệp TODO/seed rỗng/test chưa có ca không thay nghiệm thu; không tăng giờ/đầu việc chỉ vì tách thêm tệp.
