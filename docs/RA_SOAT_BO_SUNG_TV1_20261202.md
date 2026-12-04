# Rà soát và bổ sung TV1 — 02/12/2026

> Hồ sơ lịch sử theo ngày ghi trong tài liệu. Trạng thái hiện hành ngày 04/12: EXTH và CMP01 đã review đạt; TV1 xong 10/12 việc chủ trì và 7/9 review. Xem [TV1 đến 08/12](TV1_DEN_0812.md) và [đầu vào còn chờ](BAN_GIAO_CHO_TV2_TV3.md); không dùng ghi chú chờ cũ bên dưới làm trạng thái hiện tại.

Phạm vi: phần TV1 đã bàn giao đến 06/12, công cụ kiểm chứng, tài liệu và khả năng truy vết bằng chứng. Thay đổi để chưa commit/push, không thay owner/giờ/mốc mục tiêu hoặc thực thi phần EXTH/CMP01 của các thành viên khác.

## Các thiếu sót đã sửa

| Thiếu sót | Bổ sung | Kiểm chứng |
|---|---|---|
| Suite xanh có thể thiếu ca baseline hoặc một học phần/thử lỗi | Kiểm tra danh tính từng ca JUnit bắt buộc, gồm đủ ba học phần P2P/Hub và LMS/Notification down | Regression suite lớn nhưng thiếu ca, thiếu một biến thể, zero/skip đều bị từ chối |
| Một ca HTTP lỗi chưa giữ đủ hồ sơ hoặc mất tiến độ các ca trước | Luôn ghi case.json/error/cleanup/exchanges/logs và http_cases.json trong finally | Regression lỗi startup và request đều giữ lỗi/bằng chứng, không báo đạt |
| Timeout pytest chỉ dừng tiến trình cha | Dùng helper run_command đã có để dừng cây lệnh do mình tạo; giữ stdout/stderr timeout | Regression timeout giữ diagnostics; helper P2P có kiểm tra controller riêng |
| Popen kết thúc chưa đồng nghĩa cổng dịch vụ đã đóng ngay | Kiểm tra TCP, chờ đóng tối đa 5 giây; cổng còn mở bị đánh lỗi | Hai regression đóng chậm/không đóng; sáu ca HTTP thật mới đều ports_closed=true |
| Lỗi setup/dependency có thể chưa có run.json | Ghi run ban đầu trước setup; bắt lỗi và luôn ghi báo cáo kết thúc | Regression thiếu dependency giữ run failed |
| Chạy --skip-pytest có thể bị hiểu là toàn suite đạt | Trạng thái riêng http_checks_passed_pytest_not_run | Regression tách HTTP-only khỏi kiểm tra đầy đủ |
| README còn mô tả nhánh/E2E cũ; hồ sơ TV1 chưa dẫn lượt mới | Cập nhật các điểm vào và đồng bộ Excel/CSV/Markdown, giữ evidence cũ | Link/hash/định dạng/công thức được đối chiếu sau xuất |

## Kết quả lượt mới

- **193 test đạt**, không failure/error/skip; trong đó **13 regression controller** dùng fixture/mocks ở pytest temp, không coi là dữ liệu demo nghiệp vụ. [JUnit](../evidence/tv1_review_20261202/verification/full_suite.xml), [stdout](../evidence/tv1_review_20261202/verification/pytest.txt).
- **Sáu ca HTTP thật đạt**: P2P3, Hub3, P2P4, P2P Finance-down, Hub baseline down và Hub baseline LMS-down. Mỗi ca ghi request/response/GET/log/cleanup và xác nhận cổng đóng. [Ca](../evidence/tv1_review_20261202/verification/http_cases/), [tổng hợp](../evidence/tv1_review_20261202/verification/run.json).
- Dùng lại venv đã được tạo/cài sạch trong lượt TV1 trước, cài từ requirements; không tự nhận đã cài mới venv trong mọi lượt chạy. Môi trường/packages và hash source trong run.json. Backend nghiệp vụ không đổi ở lần rà này; thêm công cụ kiểm chứng và test controller.
- Lượt kiểm tra cổng ngay sau shutdown ban đầu phát hiện cổng Hub chưa đóng tại thời điểm probe. Giữ kết quả failed ở diagnostics/port_check_attempt1; sau sửa chờ có giới hạn, đã chạy lại toàn suite và sáu ca. Không sửa bằng chứng failed thành passed.
- Các số 180-test, 50 Newman và sáu ca của lần bàn giao trước giữ đúng lịch sử. Lượt này không chạy lại Newman; không thay 50 cũ thành số mới.

## Phần còn thiếu thuộc phạm vi khác

EXTH/Hub4, CMP01 so sánh đủ bốn cấu hình, FAILH bốn app và phần tổng hợp M04/M05 vẫn còn thiếu sản phẩm tương ứng. Chương 5–6 còn khung thuộc TV3; không điền kết quả chưa có. Chín việc kỹ thuật TV1 đã chốt tiếp tục giữ trạng thái/HT thực tế; thủ tục/chữ ký không được đưa trở lại làm cổng chặn.


## Đồng bộ dự án ngày 03/12/2026

README, hướng dẫn bắt đầu/ghép nối, contract, ma trận test, bản đồ cấu trúc và README của các module đã hoàn thành được cập nhật theo code/bằng chứng hiện hành. Các trang TC-01/02/03/06/09 dẫn đúng kết quả đã chốt; không còn ghi runner, Finance hoặc logger đang là khung. Hồ sơ 01/12 được ghi rõ là lịch sử.

Ba hướng dẫn commit lỗi thời được bỏ cùng liên kết/danh mục liên quan. Dọn các .gitkeep không còn cần và cache tự sinh; giữ venv, runtime DB, Git worktree, nguồn sơ đồ và các snapshot/log/JSON/JUnit gốc.

Chạy lại bằng `.venv` hiện có: **193 test, sáu ca HTTP đạt**, source_unchanged_during_run=true; từng ca xác nhận tiến trình thoát và cổng đóng. Không chạy lại Newman, không coi đây là cài sạch ba máy. [Run mới](../evidence/project_sync_20261203/verification/run.json), [JUnit](../evidence/project_sync_20261203/verification/full_suite.xml), [đối chiếu đồng bộ](../evidence/project_sync_20261203/synchronization.json).

Giữ nguyên toàn bộ code nghiệp vụ/test, 40 dòng kế hoạch và các file chưa hoàn thiện của TV2/TV3. EXTH/CMP01/FAILH, ENV01/GUIDE01 và nội dung báo cáo/mốc chung chưa đủ vẫn theo đúng trạng thái hiện tại. Không stage, commit hoặc push.


## Rà soát tiếp phần TV1 đến 08/12

Tái hiện được lỗi công cụ kiểm tra gói tin summary thành công khi thiếu JUnit/HTTP, và công cụ tạo gói có thể đưa `.ENV.json` vào ZIP. Đã sửa cùng cơ chế snapshot ZIP, báo cáo giai đoạn/lỗi và CSV bị thiếu/thừa ô. Bộ quy tắc trong tools/delivery_contract.py dùng chung cho controller và bước kiểm tra gói ngoài.

52 test tập trung đạt; gói mới giải nén vào venv mới đạt 228 test và sáu ca HTTP. [Kết quả và phạm vi giữ nguyên](../evidence/tv1_reaudit_20261203/review.json), [pipeline mới](../evidence/tv1_reaudit_20261203/unpacked/verification.json). Không sửa bằng chứng cũ, không làm thay EXTH/CMP01/FAILH hoặc báo cáo cuối; chưa commit/push/nộp.
