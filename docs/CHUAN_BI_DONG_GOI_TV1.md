# TV1/PACK01 và SUB01 — chuẩn bị đến 08/12

> Hồ sơ của lượt trước; giữ số liệu và kết luận theo thời điểm ghi nhận. Source đã có sửa lỗi tiếp sau, kết quả hiện hành là 280 test/bảy ca HTTP và bộ fixture bốn cấu hình. Xem [rà soát sâu mới nhất](RA_SOAT_SAU_TOAN_BO_20261204.md) và [trạng thái TV1 đến 08/12](TV1_DEN_0812.md); không dùng số test, hash hoặc danh sách chờ cũ bên dưới làm trạng thái hiện tại.

> Hiện hành 04/12: TV1 yêu cầu chuẩn bị thư mục để tự nộp, hạn 08/12 theo thông báo lịch thi sớm. Xem [phần việc và thư mục bàn giao](TV1_DEN_0812.md), [kiểm tra 04/12](../evidence/tv1_ready_20261204/README.md). Các kết quả ghi ngày 03/12 dưới đây là lịch sử, không phải kết quả mới nhất. PACK01/SUB01 vẫn chờ đúng đầu vào.

> Rà soát sâu sau EXTH ngày 03/12: bản ZIP giải nén trong venv mới đạt **235 test và bảy ca HTTP**, gồm Hub4; đối chiếu độc lập JUnit, dữ liệu, cleanup, cổng và hash nguồn. [Kết quả](../evidence/deep_sync_20261203/unpacked/verification.json). Các lượt cũ bên dưới giữ đúng số liệu lịch sử; chưa chốt PACK01/SUB01 hoặc nghiệm thu toàn nhóm.

> Rà soát TV1 mới nhất: **228 test và sáu ca HTTP đạt từ ZIP trong venv mới**, có đối chiếu độc lập JUnit/HTTP/cleanup/hash. [Chi tiết](../evidence/tv1_reaudit_20261203/review.json). Các số 209/193 dưới đây thuộc lượt lịch sử; chưa nghiệm thu gói cuối hoặc nộp bài.

PACK01 chính thức chờ FINAL01/M05; SUB01 chờ M06 và kênh nộp thực tế. Phần có thể triển khai độc lập đã có công cụ tạo ZIP, kiểm tra manifest/hash và kiểm tra bản giải nén trong venv mới. Phạm vi đầy đủ: [TV1 đến 08/12](TV1_DEN_0812.md).

## Kiểm tra đầu vào trước khi tạo gói cuối

```powershell
./.venv/Scripts/python.exe tools/package_submission.py --check-only
```

Lệnh chỉ đọc kế hoạch và trạng thái PDF, không tạo gói hoặc sửa tiến độ. Kiểm tra cả các phụ thuộc của FINAL01/M05, không chỉ hai dòng tổng hợp. QA01 có thể chuẩn bị song song với PACK01; M06 vẫn chờ cả hai. Kiểm tra header/kết thúc PDF không thay review nội dung và trình bày của TV3/FINAL01.

## Tạo bản nháp để thử độc lập

ZIP phải đặt ngoài thư mục source để tránh đóng gói lồng:

```powershell
./.venv/Scripts/python.exe tools/package_submission.py --draft --output ../outputs/chu_de_05_DRAFT_moi.zip
```

Không ghi đè ZIP cũ. Gói gồm code/config mẫu, seed, tài liệu/báo cáo hiện có và bằng chứng; giữ .patch và runtime/README.md; bỏ venv/cache/runtime DB/.env thật. Manifest ghi kind=draft, final_acceptance=false và các đầu vào còn thiếu. File được đọc lại kiểm tra CRC/hash trước khi công bố ZIP.

## Kiểm tra bản giải nén

```powershell
./.venv/Scripts/python.exe tools/verify_package.py --archive ../outputs/chu_de_05_DRAFT_moi.zip --output evidence/unpacked_check_moi --run-checks
```

Chọn output mới/rỗng. Công cụ xác minh từng member với manifest trước khi giải nén; bản giải nén nằm trong thư mục tạm. Sau đó tạo venv mới, cài requirements, chạy pip check, kiểm tra cấu trúc và tools/verify_tv1_delivery.py của chính bản trong ZIP. Kết quả/lỗi/log được giữ ở output; thư mục giải nén và venv tạm được dọn sau lượt kiểm tra.

Nếu cần tái lập đúng bộ phiên bản đã kiểm chứng, truyền `--constraints` trỏ đến danh sách phiên bản của lượt đó. Đây là môi trường kiểm chứng gói TV1, không tự chốt ENV01/GUIDE01 của TV2/TV3. Bỏ --run-checks chỉ kiểm tra archive/hash, báo rõ chưa chạy chương trình.

## Chốt bản cuối và nộp khi đủ đầu vào

- [x] Có công cụ tạo gói và kiểm tra lỗi ghi/ghi đè, lọc dữ liệu cục bộ và phụ thuộc trước gói cuối.
- [x] Có công cụ kiểm tra hash/giải nén/venv mới và giữ báo cáo lỗi.
- [ ] Nhận FINAL01/PDF thật, M05 đầy đủ và các phụ thuộc đã hoàn thành.
- [ ] Tạo submission_candidate bằng lệnh đóng gói bỏ --draft; kiểm tra lại chính ZIP đó bằng verify_package.
- [ ] Review nội dung PDF, hình/bảng/link và đủ bốn cấu hình; chốt M06 sau khi nhóm tự demo.
- [ ] Xác định kênh nộp, tên gói/thông tin nhóm và nộp đúng file đã kiểm tra; lưu biên nhận thực tế.

Cả draft và submission_candidate đều có final_acceptance=false: tool không thay hành động nghiệm thu/nộp. Không có chữ ký hoặc Form bắt buộc được thêm vào. PACK01/SUB01 chỉ chuyển Hoàn thành khi đúng công việc đã thực hiện.

## Lượt kiểm chứng đã thực hiện ngày 03/12

Bản DRAFT đã giải nén và chạy trong venv mới: 209 test, sáu ca HTTP đạt; pipeline giữ manifest/hash, pip check, JUnit, cleanup và log lỗi. [Kết quả](../evidence/tv1_until_0812_20261203/unpacked/verification.json). Gói cuối hiện vẫn bị chặn; PACK01/SUB01 chưa được đánh dấu hoàn thành.


## Đối chiếu bằng chứng sau rà soát

Bộ kiểm tra gói đối chiếu độc lập JUnit, danh sách bảy ca HTTP (gồm Hub4) và từng case.json, xác nhận cleanup/đóng cổng và hash mã nguồn trong bản giải nén. Thiếu/sai bất kỳ phần nào bị báo failed dù summary con ghi passed. Quy tắc này dùng chung với công cụ thu bằng chứng trong tools/delivery_contract.py.

verification.json được ghi ngay khi bắt đầu, có stage đang chạy và giữ lỗi khi thất bại. ZIP đầu vào được chụp thành bản sao để giải nén/kiểm tra nhất quán; nếu ZIP gốc bị thay trong lúc kiểm tra, kết quả bị báo failed. Các điều kiện gói cuối vẫn chờ nguyên các đầu vào của nhóm.
