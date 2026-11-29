# Bài tập lớn — Nhập môn Tích hợp Hệ thống (RIPT1305)

## Chủ đề 05: So sánh Point-to-Point và Hub-and-Spoke trong EAI

Nhóm 3 người xây dựng mô hình đăng ký học phần với Academic, LMS và Finance; chạy cùng một nghiệp vụ qua hai kiến trúc, sau đó bổ sung Notification và kiểm tra lỗi Hub.

**Tình trạng:** đã có khung thư mục và tài liệu thiết kế/kế hoạch. Các đường dẫn service, script và test dưới đây là sản phẩm sẽ triển khai; chưa được coi là mã chạy được. Việc cập nhật tài liệu không đồng nghĩa đã nghiệm thu code.

- Lịch ban đầu: 28/11–08/12/2026; kế hoạch điều chỉnh ngày 29/11/2026.
- 08/12 là mốc nội bộ kế thừa từ kế hoạch trước. Hai ảnh đề chưa xác nhận hạn nộp chính thức; TV1 xác minh ở M01 và điều chỉnh lịch nếu cần.
- TV1 là nhóm trưởng; TV2 và TV3 là ký hiệu chờ thay tên thật của thành viên.
- Form đăng ký được giữ để nhóm tự kiểm tra: https://forms.gle/dAgbeoGXz3dBVdDK7. Tài liệu này không xác nhận Form đã được gửi.

## 1. Phạm vi và lựa chọn của nhóm

Các yêu cầu từ đề: trao đổi dữ liệu thật giữa ứng dụng độc lập; hai kiến trúc chạy cùng luồng nghiệp vụ; thêm Notification và chỉ ra thay đổi; hai sơ đồ; bảng số kết nối thực tế và quy luật tăng; kiểm tra Hub tạm ngừng; báo cáo, mã/config/dữ liệu giả lập, hướng dẫn chạy và bằng chứng kiểm thử. Mọi thành viên phải hiểu toàn bộ demo.

Lựa chọn triển khai của nhóm: Python 3.12, FastAPI, HTTP/JSON đồng bộ, SQLite riêng cho từng service, Postman và pytest. Đây không phải bộ công nghệ bắt buộc của đề. Phiên bản dependencies cụ thể sẽ được chốt sau khi chạy thật ở ENV01.

Notification chỉ ghi nhận gửi giả lập, không gửi email/SMS thật. Không triển khai giao diện lớn, xác thực, Docker, RabbitMQ, HA hoặc giao dịch phân tán trong phạm vi cốt lõi. Đo latency là OPT01, có thể bỏ khi thiếu thời gian.

## 2. Luồng nghiệp vụ và nguyên tắc chung

1. Academic nhận `student_id`, `course_code`, `semester`, kiểm tra dữ liệu và lưu đăng ký với mã định danh.
2. Academic tạo sự kiện có sẵn tên người học, số tín chỉ và người nhận thông báo giả lập.
3. P2P: Academic ánh xạ payload rồi gọi LMS và Finance trực tiếp. Hub: Academic chỉ gửi sự kiện đến Hub; Hub ánh xạ và định tuyến.
4. Finance tự tra đơn giá và tính `amount = credits × unit_price`. Hub và Academic không sở hữu công thức/đơn giá học phí.
5. Khi mở rộng, thêm Notification để thông báo **đã ghi nhận yêu cầu đăng ký**, không khẳng định học phí đã xử lý thành công.
6. Lưu kết quả riêng từng đích: `SUCCESS`, `PARTIAL` hoặc `FAILED`. Một đích lỗi không ngăn việc thử gửi đến các đích khác. Không có tự động retry POST, replay hay rollback liên ứng dụng trong bản tối thiểu.

Contract và quy tắc HTTP chi tiết: [docs/API_CONTRACT.md](docs/API_CONTRACT.md). Đây là bản dự thảo chờ nhóm review ở API01, không phải biên bản đã chốt.

## 3. Thành phần và quyền sở hữu tệp

| Thành phần | Cổng | Dữ liệu riêng | Chủ trì |
|---|---|---|---|
| Academic | 8001 | `academic.db` | TV1; gồm `p2p_client.py` và `hub_client.py` |
| LMS | 8002 | `lms.db` | TV2 |
| Finance | 8003 | `finance.db` | TV3 |
| Notification | 8004 | `notification.db` | TV3 |
| Hub Router/Transformers/API | 8000 | Đọc/ghi qua module logger | TV2: `hub/app.py`, `router.py`, `routes.json`, `transformers.py` |
| Hub Logger | Dùng trong Hub | `hub_logs.db` | TV3: `hub/logger.py`; interface chốt với TV2 |
| Config/HTTP client cơ bản | — | — | TV1 |
| Script chạy/reset và khung E2E | — | — | TV3; mỗi người viết test của phần mình |

Chế độ cấu hình dự kiến thống nhất: `ARCH=P2P` hoặc `ARCH=HUB`; `ENABLE_NOTIFICATION=0` hoặc `1`. Trong kiến trúc Hub, cờ Notification chỉ điều khiển Hub; không đổi Academic để thêm đích. Không tiếp tục dùng lẫn `MODE=P2P_3APP`, `MODE=HUB`, `MODE=HUB_4APP`.

## 4. Kế hoạch và cách theo dõi

- [Excel theo dõi chính](plan/IMPLEMENTATION_PLAN.xlsx): hai sheet `KeHoachChiTiet` và `TongHopPhanCong`; có mã việc, chủ trì, review, ưu tiên, trạng thái, lịch, giờ ước tính, phụ thuộc, nghiệm thu và bằng chứng.
- [CSV UTF-8 BOM](plan/IMPLEMENTATION_PLAN.csv): cùng các dòng công việc, dùng để nhập Sheets/Excel.
- [Markdown](plan/IMPLEMENTATION_PLAN.md): cùng dữ liệu công việc, thêm mốc và hướng dẫn đọc.
- [Phân tích yêu cầu](docs/PHAN_TICH_YEU_CAU_CHU_DE_5.md), [phân công](docs/PHAN_CONG_CONG_BANG.md), [ma trận test](docs/TEST_MATRIX.md), [đề cương báo cáo](report/DE_CUONG_BAO_CAO.md).

P0 là công việc trực tiếp phục vụ yêu cầu/mốc nghiệm thu; P1 là công việc hỗ trợ nhóm đã chọn cho bản demo; P2 là tùy chọn. P0/P1 đều nằm trong kế hoạch cơ sở. Ưu tiên không phải mức độ khó và không thay thế việc ước lượng giờ.

Giờ là công sức dự kiến cho từng người, gồm code, kiểm tra và sửa lỗi thông thường. Giờ ở dòng ALL tính cho **mỗi** thành viên; tổng công sức nhóm phải nhân phần ALL với 3. Không kết luận công bằng dựa vào số dòng bằng nhau. Rà soát lại giờ ở M03.

Excel là bản theo dõi chính; khi đổi chủ trì, lịch, trạng thái hoặc nội dung, cập nhật CSV/Markdown trong cùng lần bàn giao. Không sửa tay các công thức tổng hợp. Ô ngày rà soát ở `TongHopPhanCong!B2` điều khiển số việc quá hạn; cập nhật khi họp tiến độ. Chỉ đánh dấu hoàn thành khi có bằng chứng và người review xác nhận.

## 5. Mốc nghiệm thu nội bộ

| Mốc | Ngày dự kiến | Bàn giao |
|---|---|---|
| M01 | 29/11 | Chốt phạm vi, contract dự thảo, interface và xác minh hạn nộp |
| M02 | 01/12 | Bốn ứng dụng chạy độc lập và test nghiệp vụ cơ bản |
| M03 | 03/12 | P2P/Hub ba ứng dụng; lưu phiên bản trước mở rộng |
| M04 | 04/12 | Cả hai cách thêm Notification; đủ diff và đối soát |
| — | 05/12 | Kiểm thử lỗi, môi trường cài đặt và README dùng được |
| M05 | 06/12 | Cài sạch, chạy chéo và ghi nhận lỗi thực tế |
| M06 | 07/12 | Báo cáo/gói nộp đã kiểm tra và tập bảo vệ |
| — | 08/12 | Dự phòng và nộp theo hạn/kênh đã xác nhận |

## 6. Cấu trúc dự kiến

```text
plan/         # Excel, CSV và Markdown của cùng một kế hoạch
docs/         # Yêu cầu, phân công, API contract, ma trận test, sơ đồ và diff
common/       # Config, logger và HTTP client tối thiểu
data/         # Seed giả lập và dữ liệu test
services/     # academic/, lms/, finance/, notification/
hub/          # App, router, transformers, routes và logger
scripts/      # Chạy/dừng/reset, E2E và đối soát
tests/        # Test service, mapper, logger và E2E theo kiến trúc
postman/      # Collection P2P/Hub và environment
evidence/     # Request/response, log, snapshot và bằng chứng theo TC
report/       # Đề cương, nội dung báo cáo và PDF cuối
```

## 7. Hướng dẫn chạy sẽ hoàn thiện ở GUIDE01

README phải có lệnh đã thử thực tế cho: tạo venv/cài dependencies; nạp/reset dữ liệu; khởi chạy cả bốn cấu hình; gửi đăng ký mẫu; xem dữ liệu/log; dừng riêng Hub/Finance; chạy pytest; dừng cụm và xử lý cổng bận. Mỗi lệnh kèm kết quả kỳ vọng và môi trường đã kiểm tra.

Hiện chưa có service/script để kiểm chứng các lệnh này. Không dùng tài liệu kế hoạch thay cho hướng dẫn demo đã chạy được. GUIDE01 hoàn thành ngày 05/12, trước buổi cài sạch M05.

## 8. Làm việc nhóm

Mỗi module có một người chủ trì sửa tệp. Review chéo bằng diff và chạy thử; đổi API phải cập nhật contract, test và các bên gọi. Mỗi người viết unit/E2E cho phần mình, TV3 chỉ ghép khung chạy. TV3 tổng hợp báo cáo từ nội dung từng người để tránh cùng sửa một tệp.

Có thể dùng nhánh `feat/`, `test/`, `docs/` theo quy ước nhóm; việc tạo commit, tag, push hoặc nộp được thực hiện khi người dùng/nhóm chủ động yêu cầu. **Lần chỉnh sửa kế hoạch này chỉ thay đổi tệp cục bộ, không tự commit hoặc push.**
