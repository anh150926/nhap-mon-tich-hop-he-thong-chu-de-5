# Phân công nhiệm vụ, review và trách nhiệm bàn giao

> Cập nhật ưu tiên ngày 02/12 theo chỉ đạo người dùng: chốt kỹ thuật bằng sản phẩm/test/bằng chứng, không dùng Form/chữ ký hình thức làm cổng chặn. [CHOT_KY_THUAT_TV1.md](CHOT_KY_THUAT_TV1.md) thay các yêu cầu xin xác nhận trước đây; owner/reviewer giữ để phân công, không ghi người khác đã ký.

## 1. Nguyên tắc

Nhóm có TV1 (nhóm trưởng), TV2 và TV3. Phân chia theo nhiệm vụ, sản phẩm và trách nhiệm bàn giao; các thành viên tự phối hợp để hoàn thành đúng phạm vi và hạn mục tiêu. Mỗi người có code, tích hợp, kiểm thử, review và tài liệu, đồng thời giải thích được toàn bộ demo.

TV1 chủ trì API01 và chịu trách nhiệm contract, thiết kế tích hợp chung. TV2 review ACA01, CLI01 và REP03 để đối chiếu contract, validation, ID và trạng thái Academic. TV2 chủ trì Hub/router/mapper; TV3 chủ trì Finance/chống lặp/đối soát. Giữ nguyên người phụ trách và reviewer trong kế hoạch.

## 2. Quyền sở hữu

| Mảng | TV1 | TV2 | TV3 |
|---|---|---|---|
| Thiết kế/khởi tạo | Chủ trì API contract; chốt đề tài được chỉ định/repo; config và HTTP client | Xác nhận contract phía Hub/LMS ở M01; chốt môi trường sau chạy thật | Seed, ma trận test, đề cương, khung Postman |
| Ứng dụng | Academic và quy tắc đăng ký | LMS | Finance tính học phí; Notification giả lập |
| Tích hợp | P2P client; Academic Hub client; mở rộng P2P | Hub API/router/mapper/routes; mở rộng Hub | Hub logger; runner/fixture và đối soát |
| Kiểm thử | Academic/client; P2P, mở rộng, Finance lỗi và validation phía P2P | LMS/Hub/mapper; Hub, mở rộng, SPOF, Finance lỗi và validation phía Hub | Finance/Notification/logger; nhận lặp; khung chạy và tổng hợp |
| Tài liệu | Sơ đồ P2P, chương 1–2 và nội dung P2P chương 4 | Sơ đồ Hub, chương 3–4, câu hỏi bảo vệ | Sequence, chương 5–6; README và ghép báo cáo |
| Chốt nộp | Đóng gói, chạy bản giải nén và nộp khi nhóm chốt | Review theo cột phụ trách; kiểm tra môi trường | Review theo cột phụ trách; tổng hợp evidence |

Mỗi việc có một reviewer chính khác người chủ trì, ghi trong kế hoạch. TV3 chỉ cung cấp khung E2E, TV1/TV2 viết ca test của nhánh mình. README do TV3 ghép nhưng từng chủ module phải cung cấp lệnh/response thật.

## 3. Ranh giới tệp

- TV1: `docs/API_CONTRACT.md`, ví dụ JSON trong `data/examples/`, `services/academic/`, `common/`, `tests/test_e2e_p2p.py`.
- TV2: `services/lms/`, `hub/app.py`, `router.py`, `routes.json`, `transformers.py`, `tests/test_e2e_hub.py`.
- TV3: `services/finance/`, `services/notification/`, `hub/logger.py`, script, fixture dùng chung, test nhận lặp và bản báo cáo ghép.
- TV1 chủ trì API01 và ghi contract; TV2/TV3 xác nhận interface logger ở M01, TV3 review API01 chính thức. Reviewer có thể thay theo phân công trong bảng, nhưng thay contract phải được các bên dùng xác nhận.
- Mỗi tệp có một người chịu trách nhiệm. Khi hỗ trợ, chia phần độc lập và xác nhận bàn giao trước; không để ba người cùng sửa một file app/báo cáo tổng.

## 4. Làm song song và nhận bàn giao

Giai đoạn chỉ nhóm việc, không ép thứ tự toàn nhóm. Contract đủ thì các service/client/mapper/logger có thể làm theo đầu vào ghi ở từng dòng. Việc cần stub được phép phát triển với stub nhưng chưa được dùng mock làm bằng chứng E2E.

E2EP và E2EH nghiệm thu/lưu baseline riêng trước khi mở rộng. EXTP không chờ nhánh Hub; EXTH không chờ nhánh P2P. M03 chỉ tổng hợp. Ca lỗi mỗi nhánh chạy khi nhánh đó đủ đầu vào, không chờ M04. M02/M03/M04/M05 có checklist từng người; M01/M06 là buổi chung.

Việc cùng người phải xếp thời gian riêng. Test tắt dịch vụ chỉ chạy song song khi có cụm/cổng/DB riêng; nếu chung một cụm thì chạy lần lượt. Nhóm ưu tiên sử dụng khoảng chờ để review, chuẩn bị test/tài liệu hoặc làm việc độc lập, không tạo thêm việc đang dở không kiểm soát.

## 5. Review, xong sớm và xử lý chậm

Hoàn thành khi đủ sản phẩm, điều kiện nghiệm thu, bằng chứng và reviewer xác nhận. Điền ngày thực tế, giữ ngày mục tiêu để đối chiếu. Xong sớm thì bàn giao ngay để người nhận kéo việc phụ thuộc lên khi còn khả dụng.

Nếu nguy cơ trễ: ghi phần còn lại, ngày dự báo, lý do và các mã bị chặn trong Ghi chú; báo trong ngày. Nhánh độc lập tiếp tục. P1 đang chặn mốc được tạm nâng P0 có lý do; người rảnh hỗ trợ review/test hoặc nhận phần độc lập được thống nhất. Không tự dời toàn bộ lịch, đổi contract ngầm hoặc đánh dấu xong trước bằng chứng.

Người chủ trì sửa lỗi module mình; reviewer kiểm tra lại các ca bị ảnh hưởng. OPT01 bỏ trước khi chậm; không cắt yêu cầu đề, bước kiểm thử bắt buộc hay chạy bản giải nén. Không thêm HA/broker hoặc tính năng thương mại chỉ để chia đều việc.

## 6. Chạy chéo và chốt nộp

Mục tiêu GUIDE01 ngày 05/12, cài sạch M05 ngày 06/12, chốt báo cáo/gói và tập bảo vệ ngày 07/12. Hạn hoàn thiện/nộp là 08/12/2026 theo thông báo TV1 ngày 04/12 về lịch thi sớm; có thể nộp sớm khi đủ điều kiện. TV1 tự nộp theo kênh giảng viên. Giữ ngày mục tiêu từng việc để đối chiếu; dự báo hiện tại xem [phân tích phụ thuộc và tiến độ](../plan/SCHEDULE_ANALYSIS.md).

Mỗi người phải chạy được hai kiến trúc, mở rộng và ít nhất một tình huống lỗi trên môi trường mình; ghi đúng số máy và kết quả. Khi tập bảo vệ, giải thích phần của hai bạn, số kết nối, mapping và trạng thái dữ liệu khi Finance/Hub dừng.

Quy tắc chi tiết: [DIEU_PHOI_CONG_VIEC.md](DIEU_PHOI_CONG_VIEC.md). Cập nhật tài liệu không tự xác nhận công việc đã xong; ADM01 đã chốt Hoàn thành ngày 03/12 theo xác nhận người dùng: giảng viên chỉ định đề tài, nhóm tự chốt và repo đã hoạt động; không có bước đăng ký Form. Không tự commit, tag, push hoặc nộp bài trong lần chỉnh tài liệu này.

## 7. Bản đồ tệp để triển khai

Đã dựng file khung theo vai trò ở [CAU_TRUC_DU_AN.md](CAU_TRUC_DU_AN.md); từng người bắt đầu theo [HUONG_DAN_BAT_DAU.md](HUONG_DAN_BAT_DAU.md). Khung chapter và contributions giúp tránh cùng sửa báo cáo tổng. Tệp TODO/seed rỗng/test chưa có ca không thay nghiệm thu; không phát sinh đầu việc chỉ vì tách thêm tệp.
