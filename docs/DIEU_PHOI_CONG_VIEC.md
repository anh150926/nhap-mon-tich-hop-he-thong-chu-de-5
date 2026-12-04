# Điều phối ưu tiên, làm song song và thay đổi tiến độ

> Cập nhật ưu tiên ngày 02/12 theo chỉ đạo người dùng: chốt kỹ thuật bằng sản phẩm/test/bằng chứng, không dùng Form/chữ ký hình thức làm cổng chặn. [CHOT_KY_THUAT_TV1.md](CHOT_KY_THUAT_TV1.md) thay các yêu cầu xin xác nhận trước đây; owner/reviewer giữ để phân công, không ghi người khác đã ký.

Áp dụng cho Chủ đề 05, nhóm TV1/TV2/TV3. Đây là quy tắc kế hoạch; không xác nhận việc đã hoàn thành. Hạn hoàn thiện/nộp 08/12/2026 theo thông báo TV1 ngày 04/12 về lịch thi sớm; chưa có giờ/kênh nộp cụ thể. TV1 tự nộp. Nguồn theo dõi chính: `plan/IMPLEMENTATION_PLAN.xlsx`.

## 1. Đọc đúng mức ưu tiên

| Mức | Ý nghĩa điều phối | Cách xử lý |
|---|---|---|
| P0 | Mở đường cho nhiều việc hoặc bảo vệ mốc nghiệm thu đang cần | Làm trước khi đủ đầu vào; không tự chen ngang một việc đang làm mà không bàn giao |
| P1 | Cần hoàn thành trong phạm vi cơ sở, nhưng có thể xếp lại theo khả dụng | Làm khi sẵn sàng; nếu trở thành đầu vào đang chặn mốc thì tạm nâng P0 và ghi lý do |
| P2 | Bổ sung, không là điều kiện đạt đề | Chỉ làm khi phần cơ sở an toàn; bỏ trước khi thiếu thời gian |

Mức ưu tiên không phải độ khó, không phải yêu cầu nào của giảng viên và không phải tên giai đoạn. Một việc ngắn như contract/seed có thể P0 vì chặn nhiều người. Một việc bắt buộc như Notification có thể P1 ở đầu kỳ vì chưa cần cho baseline; khi hai nhánh chờ nó thì nâng P0. Không hạ yêu cầu đề xuống tùy chọn để làm lịch đẹp hơn.

Mỗi dòng có **Lý do ưu tiên** và **Nếu bị trễ**. Không dùng một quy tắc “backend luôn High, tài liệu luôn Low”: README, evidence hoặc đóng gói chưa xong có thể chặn nộp dù code đã chạy.

## 2. Tách điều kiện bắt đầu và điều kiện nghiệm thu

- **Chờ để bắt đầu (FS):** đầu vào cần được nghiệm thu trước khi bắt đầu. Chẳng hạn code dùng chung cần contract ổn định.
- **Chờ để nghiệm thu:** có thể chuẩn bị phần độc lập; phần kết quả cuối và review phải đợi đầu vào thật. Đây không phải quyền làm hết việc rồi ghi kết quả đoán trước.
- Các cột giai đoạn và ngày bắt đầu mục tiêu chỉ để nhóm/theo dõi, không có nghĩa phải làm lần lượt hết giai đoạn trước mới sang giai đoạn sau.

Ví dụ: có API contract thì TV2 viết mapper ngay, không cần Hub Router hoàn thành. Client có thể viết với stub theo contract, nhưng E2E phải gọi service thật. Có thể viết lý thuyết/khung báo cáo sớm; phần kết quả, sơ đồ cuối và nhận xét chỉ hoàn thiện sau evidence thật.

## 3. Những nhóm việc có thể triển khai song song

| Đầu vào đã đủ | Nhánh TV1 | Nhánh TV2 | Nhánh TV3 | Giới hạn |
|---|---|---|---|---|
| M01/API01 | CFG01; chuẩn bị lý thuyết REP01 khi rảnh | MAP01 theo contract; LMS/Hub sau CFG01 | DAT01, khung DOC01 | Cùng người phải xếp riêng; contract đổi thì cập nhật bên dùng |
| Contract/config | ACA01, P2P01, CLI01 | LMS01, HUB01, MAP01 | FIN01, RUN01, LOG01, E2E00 | Không đợi mốc M02 mới được code; test thật vẫn cần service thật |
| Client và service từng nhánh sẵn sàng | E2EP, lưu baseline P2P | E2EH, lưu baseline Hub | NOT01, DUP01 theo đầu vào thực tế | Mỗi baseline có bằng chứng/reviewer riêng |
| Baseline riêng và NOT01 đạt | EXTP | EXTH | Chuẩn bị CMP01, cập nhật đối soát sau hai nhánh | EXTP không đợi E2EH; EXTH không đợi E2EP |
| Bốn app của nhánh tương ứng đạt | FAILP | FAILH | GUIDE01/REP03 phần đã có dữ liệu | Test lỗi dùng cụm riêng, hoặc xếp lần lượt trên một cụm |
| Nội dung và cài sạch sẵn sàng | Chuẩn bị PACK01 sau FINAL01 | QA01 | FINAL01 | PACK01 không cần chờ QA01; M06 vẫn chờ cả hai |

Song song là nhiều người làm các việc độc lập, hoặc chuyển sang phần chuẩn bị khi còn chờ. Không giả định một người làm hai việc cùng lúc. Mỗi tệp có một người chịu trách nhiệm; hỗ trợ bằng review/test hoặc một phần việc đã thống nhất để tránh xung đột.

## 4. Các mốc không được biến thành rào chắn không cần thiết

- M02 tổng hợp tình trạng các ứng dụng; không chặn viết Hub/client theo contract.
- E2EP/E2EH tự lưu và nghiệm thu baseline **trước khi** sửa mở rộng nhánh tương ứng. M03 tổng hợp hai baseline, không bắt nhánh đã đạt chờ nhánh còn lại mới được mở rộng.
- FAILP chỉ chờ EXTP; FAILH chỉ chờ EXTH. M04 tổng hợp đủ bốn cấu hình và bằng chứng, không khóa mọi ca lỗi vào sau một cuộc họp chung.
- M01/M06 cần buổi chung. M02/M03/M04/M05 có checklist từng người, có thể thực hiện vào thời điểm khác nhau; mốc hoàn thành khi cả ba đã xác nhận phần của mình.

## 5. Xong sớm, có nguy cơ trễ và bị chặn

**Khi xong sớm:** giữ ngày mục tiêu làm mốc đối chiếu; điền ngày thực tế, đính bằng chứng và chuyển Chờ kiểm tra. Reviewer xác nhận rồi đánh dấu Hoàn thành. Bàn giao ngay cho bên nhận; chỉ kéo đầu việc tiếp theo lên khi FS đủ và người nhận có thời gian. Thời gian tiết kiệm được ưu tiên đóng lỗi/review/việc cơ sở, không mặc định dùng cho OPT01.

**Khi có nguy cơ trễ:** báo trong ngày với phần còn lại, lý do, mã việc chịu ảnh hưởng và thời điểm dự báo mới. Ghi ở Ghi chú; không sửa lùi ngày mục tiêu để xóa dấu chậm. Xem FS và đầu vào nghiệm thu để xác định đúng nhánh bị chặn; nhánh độc lập tiếp tục. Nâng việc P1 đang chặn mốc lên P0 có ghi lý do, nhờ người rảnh hỗ trợ review/test hoặc nhận một phần độc lập.

**Trong lúc chờ:** làm phần chuẩn bị đã ghi, viết unit test/khung Postman/tài liệu hoặc một việc độc lập cùng người phụ trách. Stub không được dùng thay bằng chứng tích hợp thật. Không nhận thêm quá nhiều việc đang dở chỉ để thể hiện bận.

**Khi dự báo vượt dự phòng:** bỏ OPT01, giảm tiện ích/trang trí, bảo vệ phần đề yêu cầu và kiểm thử/chạy bản giải nén. Báo nhóm để chỉnh công việc còn lại, rà lịch học và người hỗ trợ. Không tự dời hạn giảng viên, bỏ bằng chứng, hoặc ghi hoàn thành khi chưa chạy.

## 6. Phối hợp thực hiện

Mỗi thành viên thực hiện đúng nhiệm vụ được giao và tự phối hợp với người review. Khi thiếu đầu vào, tiếp tục phần độc lập hoặc hỗ trợ việc đang chặn theo thống nhất của nhóm. Theo dõi bằng sản phẩm, bằng chứng, trạng thái và hạn mục tiêu.

## 7. Dùng Excel và báo cáo tiến độ

- `KeHoachChiTiet`: nhiệm vụ, người phụ trách/review, hạn, trạng thái, phụ thuộc, sản phẩm và bằng chứng.
- `TongHopPhanCong`: số việc theo thành viên và trạng thái; ngày rà soát B2 dùng để đếm việc quá hạn.
- `DieuPhoiTienDo`: điều kiện bắt đầu/nghiệm thu theo trạng thái đầu vào, công việc có thể song song và phương án khi trễ.
- [Phân tích phụ thuộc và tiến độ](../plan/SCHEDULE_ANALYSIS.md): tổng hợp từ CSV, không thay trạng thái thực tế.

Sau khi đồng bộ Excel/CSV, chạy `python scripts/analyze_plan.py`. Script không đổi Excel, trạng thái, ngày mục tiêu, commit hoặc push.
