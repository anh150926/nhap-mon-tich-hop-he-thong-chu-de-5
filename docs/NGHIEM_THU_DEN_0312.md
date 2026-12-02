# Hồ sơ nghiệm thu đến hết 03/12/2026

**Ngày đối chiếu:** 02/12/2026. **Phiên bản code:** `78716caf35fb051d31c4b8e4b597a8b1dd66d2eb`. Đây là checklist bàn giao để nhóm xác nhận; không phải biên bản tự ký thay thành viên.

## Kết quả và baseline

- 180 test đạt, không failure/error/skip; 50/50 Newman: P2P 20, Hub 12, EXTP 10, FAILP 8. [Tổng hợp](../evidence/merge_review_20261202/verification.json), [JUnit](../evidence/merge_review_20261202/full_suite.xml), [Newman](../evidence/merge_review_20261202/newman/run.json).
- P2P baseline nguồn **trước EXTP**: [gói gốc](../evidence/baseline_3app/p2p/20261201_tv1/run.json), có source/snapshot hash. Lượt chạy P2P mới kiểm tra tương thích, không thay gói gốc.
- Hub baseline **trước EXTH**: commit 78716ca, [manifest](../evidence/baseline_3app/hub/20261202_merged/baseline.json), [source.zip](../evidence/baseline_3app/hub/20261202_merged/source.zip). Chưa có Notification route trong Hub.
- Quan hệ gọi nghiệp vụ baseline: P2P Academic→LMS/Finance = **2**; Hub Academic→Hub→LMS/Finance = **3**. Không đếm health/GET quan sát/client bên ngoài hoặc gọi phản hồi thành quan hệ thứ hai.
- Không dùng số test xanh thay xác nhận Form, hạn nộp hoặc người review. EXTH/CMP01 hạn 04/12; FAILH/ENV01/GUIDE01 hạn 05/12 không bị gộp vào tiêu chí hoàn thành 03/12.

## 22 đầu việc đến hết 03/12

| Mã | Chủ trì | Reviewer | Trạng thái theo dõi | Đã có / cần xác nhận |
|---|---|---|---|---|
| ADM01 | TV1 | TV2 | Đang xử lý | Repo đã merge/pull được ở 78716ca; chưa có xác nhận Form/chủ đề, đủ quyền ba thành viên hoặc hạn nộp chính thức. TV1 bổ sung xác nhận thực tế. |
| M01 | ALL | ALL | Đang xử lý | Contract/phạm vi/phân công đã có và code tương thích; chưa có xác nhận chung của ba người/hạn giảng viên. Không thay bằng thao tác merge. |
| API01 | TV1 | TV3 | Chờ kiểm tra | Contract/mẫu đã đối chiếu với hai luồng thật; TV3 và các bên liên quan xác nhận phiên bản trước khi nghiệm thu. |
| CFG01 | TV1 | TV2 | Chờ kiểm tra | Cấu hình, timeout và HTTP client đã dùng trong hai baseline; TV2 review. Không đổi giờ, mục tiêu hoặc chính sách không retry. |
| DAT01 | TV3 | TV2 | Chờ kiểm tra | Seed 5 SV/3 học phần và đơn giá giả lập dùng chung đã chạy qua hai baseline; TV2 review dữ liệu. |
| DOC01 | TV3 | TV1 | Chờ kiểm tra | Đã sửa Notification bắt buộc, timeout tối đa ba đích, SPOF và công thức đếm; ma trận/khung Postman/đề cương có bằng chứng và phần còn chờ. TV1 review. |
| ACA01 | TV1 | TV2 | Chờ kiểm tra | Academic chạy hai kiến trúc; validate/trùng nghiệp vụ/ID/trạng thái có test và HTTP thật. TV2 review. |
| LMS01 | TV2 | TV1 | Chờ kiểm tra | LMS tạo/nhận lặp/xung đột và đồng thời có test; các finding cũ đã sửa. TV1 review. |
| FIN01 | TV3 | TV2 | Chờ kiểm tra | Finance tự tính tiền; replay kiểm tra trước tra giá, giữ hóa đơn cũ khi giá đổi/mất; đóng SQLite. TV2 review. |
| NOT01 | TV3 | TV1 | Chờ kiểm tra | Notification mock có health/API/persistence, chống lặp event/registration, test đồng thời và P2P bốn app thật. TV1 review. |
| RUN01 | TV3 | TV2 | Chờ kiểm tra | Ba profile P2P3/Hub3/P2P4 start/stop/reset đạt; cổng đóng, DB tạm xóa, metadata giữ khi dừng lỗi. Hub4 vẫn chờ EXTH. TV2 review. |
| M02 | ALL | ALL | Chờ kiểm tra | Bốn app có health và test; P2P4 smoke chạy đủ bốn service. Hồ sơ kỹ thuật sẵn sàng, chờ ba người xác nhận bàn giao/biên bản. |
| LOG01 | TV3 | TV2 | Chờ kiểm tra | Hub ghi/truy vấn từng delivery theo event_id, đúng hai đích baseline; test lỗi/log/persistence đạt. TV2 review. |
| E2E00 | TV3 | TV1 | Chờ kiểm tra | Fixture/cổng/DB riêng, smoke dùng ID phản hồi thật; teardown kiểm tra đóng cổng và reset. P2P3/Hub3/P2P4 đạt; TV1 review. |
| P2P01 | TV1 | TV2 | Chờ kiểm tra | Baseline P2P ba app thật, invoice/enrollment/ID khớp; Newman 20/20 đạt. TV2 review; source trước EXTP được giữ nguyên. |
| HUB01 | TV2 | TV1 | Chờ kiểm tra | Hub thật đã ghép mapper/logger, validation/ACK và lỗi từng đích; baseline Hub 12/12 Newman đạt. TV1 review. |
| MAP01 | TV2 | TV3 | Chờ kiểm tra | Mapper giữ event/registration ID, đúng schema LMS/Finance, không tính học phí; unit và baseline thật đạt. TV3 review. |
| CLI01 | TV1 | TV2 | Chờ kiểm tra | Academic chỉ gửi Hub ở ARCH=HUB; test response/timeout/503 và E2EH đạt. TV2 review. |
| DUP01 | TV3 | TV2 | Chờ kiểm tra | Ba API đích trả 201 mới, 200 replay, 409 xung đột; count giữ một. Bằng chứng TestClient trong tiến trình, không nhận là E2E qua cổng. TV2 review. |
| E2EP | TV1 | TV3 | Chờ kiểm tra | Sáu ca HTTP baseline P2P và Newman 20/20 đạt; nguồn trước EXTP còn nguyên. Đã ghép E2E00; TV3 review. |
| E2EH | TV2 | TV3 | Chờ kiểm tra | Sáu ca HTTP Hub và Newman 12/12 đạt; snapshot/manifest commit 78716ca trước EXTH đã lưu. TV3 review. |
| M03 | ALL | ALL | Chờ kiểm tra | Đã có baseline P2P trước EXTP và Hub 78716ca trước EXTH, code/hash/evidence và đối chiếu quan hệ 2/3. Hồ sơ sẵn sàng, chờ ba người nghiệm thu. |

## Thông tin cần nhóm điền khi xác nhận thực tế

| Nội dung | Người xác nhận | Ngày xác nhận | Đường dẫn / nhận xét |
|---|---|---|---|
| ADM01: Form/chủ đề, quyền đủ ba thành viên, hạn/kênh nộp giảng viên | Chưa xác nhận | — | — |
| M01: Ba người thống nhất contract/phạm vi/phân công | Chưa xác nhận | — | — |
| M02: Ba người xác nhận bàn giao bốn service | Chưa xác nhận | — | — |
| M03: Ba người xác nhận hai baseline, phiên bản và số quan hệ | Chưa xác nhận | — | — |

Review theo bảng trên; ghi người/ngày/bằng chứng vào biên bản này hoặc dẫn tới PR/biên bản thực tế. Sau xác nhận mới chuyển dòng tương ứng sang Hoàn thành và điền HT thực tế, rồi đồng bộ Excel/CSV/Markdown. Không suy ngày bắt đầu từ commit timestamp. Ngày 02/12 trong ghi chú là ngày có bằng chứng kiểm tra, không phải ngày ký nghiệm thu.

## Các chỉnh sửa trong lần bàn giao này

- DOC01 sửa Notification là phần mở rộng bắt buộc, timeout tối đa ba đích, SPOF và quy ước đếm; không ghi toàn bộ TC chưa chạy khi đã có bằng chứng một phần.
- Baseline Hub có định danh commit, snapshot và hash tái lập; không sửa môi trường/JSON lịch sử thành môi trường của lượt mới.
- 22 dòng kế hoạch được cập nhật trạng thái/bằng chứng/ghi chú, không thay owner/reviewer, ưu tiên, giờ, dependency, mục tiêu hoặc ngày thực tế. M02/M03 Chờ kiểm tra; ADM01/M01 tiếp tục Đang xử lý.
- Bảng ưu tiên Markdown được sửa về đúng tám cột, bảng chi tiết giữ 24 cột và khớp Excel/CSV. Mô phỏng lịch cũ vẫn là snapshot giả định, chưa phải khối lượng còn lại thực tế.
