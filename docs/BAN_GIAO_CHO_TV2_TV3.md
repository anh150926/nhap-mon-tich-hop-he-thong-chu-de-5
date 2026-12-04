# Đầu vào còn chờ TV2/TV3 — 04/12/2026

> Cập nhật sau đồng bộ Git 04/12: FAILH, ENV01, GUIDE01 và phần REP02 đã có sản phẩm được ghép. Xem [biên bản đồng bộ](GIT_SYNC_20261204.md) để đối chiếu; các danh sách chờ và kết quả trước lượt ghép bên dưới được giữ theo thời điểm ghi nhận.

Hạn hoàn thiện 08/12 theo thông báo TV1. Giữ phân công trong kế hoạch; bảng này chuẩn bị giao nhận, không xác nhận người khác đã làm. **CMP01 đã có sản phẩm và review đạt**, không làm lại.

**Cập nhật nhận QA01 ngày 04/12:** Tài liệu TV2 đã ghép qua PR #35 và lên main qua PR #36; TV1 đã đối chiếu/sửa và kiểm chứng theo [biên bản review](REVIEW_QA01_TV1_20261204.md). REP03 đã ghép qua PR #33; phần review chéo vẫn do TV2 phụ trách. Các bảng dưới giữ tiêu chí bàn giao; không coi các đầu vào đã ghép là yêu cầu viết lại và không coi merge là hoàn thành M05/M06.

## TV2

| Mã / Hạn / Reviewer | Sản phẩm cần bàn giao | Tiêu chí kiểm tra trước ghép |
|---|---|---|
| FAILH / 05/12 / TV3 | Test Hub4, evidence/TC-05 và TC-07 | TC-05: ARCH=HUB, Notification bật, dừng đúng Hub của cụm; Academic 503/FAILED, LMS/Finance/Notification vẫn health và không có bản ghi mới. TC-07: cụm sạch riêng, Finance dừng → PARTIAL, LMS/Notification ghi đúng hai ID, Hub log từng delivery. Giữ request/response, snapshot trước/sau, health/log/cleanup và trạng thái sau khôi phục; không tự gửi bù |
| ENV01 / 05/12 / TV3 | requirements, Python/dependency versions, log cài sạch | Pin phiên bản thực sự chạy; venv mới/pip check/bốn cấu hình. packages.json của TV1 là tham khảo, không nhận là máy TV2 |
| REP02 / 06/12 / TV3 | Chương 3–4, sơ đồ Hub, phần P2P nhận từ TV1 | Tên trường/cổng/HTTP khớp contract; Hub4/diff có nguồn riêng; Finance tính tiền, Hub không tính hộ |
| QA01 / 07/12 / TV1 | Đã nhận docs/QA_BAO_VE.md và checklist tập demo; review tài liệu đạt sau sửa | [Biên bản TV1](REVIEW_QA01_TV1_20261204.md); giữ chờ phần tự chạy/giải thích của từng thành viên và các phụ thuộc nghiệm thu nhóm |

## TV3

| Mã / Hạn / Reviewer | Sản phẩm cần bàn giao | Tiêu chí kiểm tra trước ghép |
|---|---|---|
| GUIDE01 / 05/12 / TV2 | README/Postman/hướng dẫn chạy cuối | Cài → profile → start → đăng ký → GET đối soát → stop/reset; đủ P2P3/Hub3/P2P4/Hub4 và ca lỗi. Lệnh PowerShell chạy thật, xử lý cổng bận; env Postman không thay env server |
| REP03 / 06/12 / TV2 | Chương 5–6, sequence, bảng kết quả/giới hạn đã ghép qua PR #33 | TV2 review bản đã ghép: dùng CMP01 và FAILH TC-05/07 hiện có; tách unit/TestClient/HTTP và một máy/M05. Không cộng số test nhiều lượt hoặc suy Hub luôn nhanh hơn |
| FINAL01 / 07/12 / TV1 | Báo cáo Markdown và PDF thật | Đủ sáu chương/hình/bảng/nguồn/giới hạn/phần AI đúng thực tế. Render xem mọi trang, tiếng Việt rõ, hình/bảng không cắt. Tên trường/cổng/số liệu khớp source/evidence; đủ REP01/02/03 và M05 |

Finance/Notification/logger/runner đã có sản phẩm, không phải khung cần viết lại. [Đối soát CMP01](../report/connection_counts.md), [nội dung P2P TV1](../report/contributions/p2p_implementation.md), [tự luyện TV1](../report/contributions/tv1_demo_qa.md) đã sẵn để ghép.

TV2/TV3 áp dụng [quy cách báo cáo](../report/QUY_CACH_BAO_CAO.md) khi ghép: Times New Roman 13, bảng trắng chữ đen, tiêu đề 14/16; đủ lời mở đầu/mục lục/tài liệu tham khảo/phụ lục. Dùng [bản Word TV1](../report/BAO_CAO_CHU_DE_5_TV1_DRAFT.docx) làm nền định dạng, cập nhật TOC sau khi ghép. Không đưa AI làm nguồn tham khảo.

## Mốc chung

| Mốc | Đã sẵn | Còn thực hiện |
|---|---|---|
| M04 / 04/12 | EXTP/EXTH/CMP01 và bốn cấu hình | Checklist tính năng/diff/đối soát, kiểm lỗi chặn luồng chính; dừng tính năng ngoài phạm vi |
| M05 / 06/12 | Lượt TV1 một máy; công cụ kiểm ZIP/venv mới | GUIDE01/FAILH/ENV01, kết quả thật của từng thành viên/môi trường; không sao chép một log thành ba máy |
| M06 / 07/12 | Kịch bản TV1, công cụ tạo/kiểm gói | Sau PACK01/QA01, từng người tự demo và giải thích phần ngoài module, thống nhất đúng hash gói để TV1 tự nộp |

## Cách bàn giao để TV1 tiếp tục

1. Bàn giao file/commit theo mã việc, ghi phần đổi, lệnh, kết quả và vấn đề còn mở. Không sửa baseline hoặc bằng chứng cũ.
2. Tách cổng/DB/cụm; tắt dịch vụ đúng tiến trình, giữ HTTP/cleanup. Mock không thay E2E.
3. Chủ module sửa lỗi, reviewer chạy lại ca bị ảnh hưởng. Đồng bộ Excel/CSV/Markdown và phân tích phụ thuộc khi đủ sản phẩm thật.
4. TV1 review FINAL01/QA01, tạo/kiểm gói mới khi đủ đầu vào. TV1 tự nộp, thông tin kênh/biên nhận chưa biết để trống.


Rà soát sâu bổ sung 04/12: [lỗi đã sửa, bằng chứng mới và phần còn chờ](RA_SOAT_SAU_TOAN_BO_20261204.md). Giữ nguyên phân công và trạng thái các việc chưa bàn giao.
