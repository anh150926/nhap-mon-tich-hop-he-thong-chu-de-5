# Chốt kỹ thuật TV1 — 02/12/2026

> Hồ sơ của lượt trước; giữ số liệu và kết luận theo thời điểm ghi nhận. Source đã có sửa lỗi tiếp sau, kết quả hiện hành là 280 test/bảy ca HTTP và bộ fixture bốn cấu hình. Xem [rà soát sâu mới nhất](RA_SOAT_SAU_TOAN_BO_20261204.md) và [trạng thái TV1 đến 08/12](TV1_DEN_0812.md); không dùng số test, hash hoặc danh sách chờ cũ bên dưới làm trạng thái hiện tại.

> Hồ sơ lịch sử đến 03/12. Trạng thái hiện hành ngày 04/12: CMP01 đã review đạt; 10/12 việc TV1 và 7/9 review đã xong. Hạn 08/12 theo thông báo TV1; TV1 tự nộp. Xem [TV1 hiện tại](TV1_DEN_0812.md) và [đầu vào còn chờ](BAN_GIAO_CHO_TV2_TV3.md). Các số liệu/quyết định bên dưới giữ theo thời điểm ghi nhận.

> Rà soát sâu sau EXTH ngày 03/12: bản ZIP giải nén trong venv mới đạt **235 test và bảy ca HTTP**, gồm Hub4; đối chiếu độc lập JUnit, dữ liệu, cleanup, cổng và hash nguồn. [Kết quả](../evidence/deep_sync_20261203/unpacked/verification.json). Các lượt cũ bên dưới giữ đúng số liệu lịch sử; chưa chốt PACK01/SUB01 hoặc nghiệm thu toàn nhóm.

> Cập nhật đồng bộ 03/12: [PR #22](https://github.com/anh150926/nhap-mon-tich-hop-he-thong-chu-de-5/pull/22) đã đưa EXTH/Notification qua Hub vào develop. TV1 review kỹ thuật đạt: 184 test trên nhánh, smoke Hub4 1/1 và 232 test trên bản ghép với phần TV1. Các đoạn có ngày/lượt chạy trước bên dưới được giữ làm lịch sử; EXTH không còn là đầu vào thiếu. CMP01, FAILH, báo cáo cuối và kiểm tra toàn nhóm vẫn cần hoàn thiện. [Bằng chứng](../evidence/github_sync_20261203/run.json).

> Kiểm tra sau đồng bộ 03/12: **193 test và sáu ca HTTP đạt** trên venv hiện có; [kết quả](../evidence/project_sync_20261203/verification/run.json). Không đổi ngày chốt nhiệm vụ hoặc bằng chứng cài sạch gốc; phần TV2/TV3 chưa hoàn thành giữ nguyên.

> Rà soát bổ sung mới nhất: **193 test và sáu ca HTTP thật đạt**, gồm 13 regression controller; xem [RA_SOAT_BO_SUNG_TV1_20261202.md](RA_SOAT_BO_SUNG_TV1_20261202.md). Số 180 trong các phần mô tả lượt trước giữ làm lịch sử.

Người dùng yêu cầu phân tích và tự triển khai, đồng thời cho biết giảng viên không yêu cầu những xác nhận hành chính đang hỏi. Vì vậy Form/chữ ký/biên bản hình thức không được dùng làm điều kiện chặn. Đây là chốt kỹ thuật theo ủy quyền TV1, không ghi thay chữ ký TV2/TV3, không nhận đã gửi Form hoặc biết hạn nộp chính thức.

## Kết quả đã chốt

- Chín việc chủ trì kỹ thuật TV1: API01, CFG01, ACA01, P2P01, CLI01, E2EP, EXTP, FAILP, REP01: **Hoàn thành**, HT thực tế 02/12/2026.
- ADM01: **Hoàn thành**, chốt thực tế ngày **03/12/2026** theo xác nhận của người dùng: giảng viên chỉ định Chủ đề 05, nhóm tự chốt phạm vi; repo đã hoạt động. Không có bước đăng ký Form. Trạng thái này thay cho cách ghi Bỏ qua trước đó; xem [bản ghi chốt ADM01](../evidence/adm01_close_20261203.json).
- Các sản phẩm đầu vào có bằng chứng đến 03/12 và mốc kỹ thuật M01/M02/M03 được chốt theo test, snapshot và hồ sơ; không chờ ký giấy. Sau bổ sung ADM01 ngày 03/12, tổng 25 dòng Hoàn thành gồm 22 việc cá nhân và ba mốc; phân công/mục tiêu giữ nguyên.
- Sáu review có sản phẩm của TV1 đã thực hiện kỹ thuật: DOC01, LMS01, NOT01, E2E00, HUB01 và EXTH. EXTH được chốt sau PR #22 ngày 03/12; CMP01 vẫn chờ sản phẩm của TV3.
- [Suite sạch](../evidence/tv1_until_0612_20261202/clean_run/full_suite.xml): 180 test đạt; sáu ca HTTP thật; [run](../evidence/tv1_until_0612_20261202/clean_run/run.json) và [quyết định máy đọc](../evidence/tv1_until_0612_20261202/acceptance.json). Bằng chứng chạy gốc được giữ nguyên; tên pending_review của lượt chạy là trạng thái tại thời điểm tạo, không phải yêu cầu xin ký sau chỉ đạo mới.

## REP01 và công việc chung

REP01 đã có chương 1–2, nguồn tham khảo, hình P2P ba/bốn app, contribution và đối chiếu baseline. Điều kiện nội bộ CMP01 được bỏ khỏi REP01 vì bảng so sánh đủ bốn cấu hình thuộc CMP01/REP03; không sửa/đánh dấu CMP01 đạt khi script vẫn khung. EXTP vẫn là đầu vào của REP01 và đã có bằng chứng.

M04/M05 chưa chốt toàn bộ vì CMP01/đối soát và các phần chung còn thiếu; Hub4/EXTH đã có bằng chứng riêng sau PR #22, không phải thiếu chữ ký. Phần TV1 của cài sạch đã làm trên một máy/venv mới; không nhận là ba máy. Bằng chứng cài sạch cũ chưa chứa EXTH; lượt Hub4 được lưu riêng. Các việc có hạn 04–06/12 của TV2/TV3 tiếp tục theo đúng người phụ trách.

Người dùng tự commit/push như quy trình đã yêu cầu. Agent không tạo commit hoặc push trong lần chốt này.

## Phạm vi TV1 đến 08/12

Phân tích và phần chuẩn bị mới tại [TV1_DEN_0812.md](TV1_DEN_0812.md): 12 việc chủ trì, 9 review và 6 mốc chung. Mười việc chủ trì đã Hoàn thành; PACK01/SUB01 và CMP01/FINAL01/QA01 review còn chờ đầu vào tương ứng; review EXTH đã xong ngày 03/12. Gói nháp đã chạy trong venv mới đạt 209 test/sáu ca HTTP; không thay nghiệm thu gói cuối, M05/M06 hoặc hành động nộp.
