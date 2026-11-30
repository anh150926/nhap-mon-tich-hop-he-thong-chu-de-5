# Điều phối ưu tiên, làm song song và thay đổi tiến độ

Áp dụng cho Chủ đề 05, nhóm TV1/TV2/TV3. Đây là quy tắc kế hoạch; không xác nhận việc đã hoàn thành. Mốc 08/12/2026 là nội bộ, cần xác minh hạn giảng viên. Nguồn theo dõi chính: `plan/IMPLEMENTATION_PLAN.xlsx`.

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
- **Chờ để nghiệm thu:** chỉ được làm trước lượng **Giờ chuẩn bị** đã chỉ định; phần hoàn thiện còn lại và review phải đợi đầu vào thật. Đây không phải quyền làm hết việc rồi ghi kết quả đoán trước.
- **Giờ chuẩn bị** nằm trong **Giờ chủ trì**, không được cộng lần nữa. Giờ review được tính riêng cho người review.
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

## 6. Công sức và sức chứa

Tổng hợp Excel tính giờ chủ trì + review chéo + giờ công việc chung; mỗi thành viên đều tham gia code, tích hợp, test, review và tài liệu. Một dòng có reviewer chính; các góp ý thêm có thể làm trong checklist nhóm. Giờ review đã được dự trù, không coi là công việc miễn phí. TV1 (nhóm trưởng) chủ trì thêm API01 để chịu trách nhiệm contract và thiết kế tích hợp chung. TV2 nhận review ACA01 (0,75 giờ), CLI01 (0,25 giờ) và REP03 (0,5 giờ). ACA01 thêm 0,25 giờ review để đối chiếu contract do TV1 thiết kế với validation, ID và trạng thái Academic. Tổng TV1 là 31,25 giờ, TV2 và TV3 cùng 29,75 giờ; nhóm trưởng nhỉnh khoảng 5,04% so với từng bạn. Tổng nhóm là 90,75 người-giờ, tăng 0,25 giờ review; phạm vi tính năng giữ nguyên.

Mô phỏng mặc định **4 giờ/người/ngày**, có cả review/họp, tính tất cả ngày lịch trong giai đoạn. Đây là giả định chưa có lịch học/nghỉ riêng; phải chốt ở M01, không phải yêu cầu mỗi người luôn làm đủ bốn giờ. Nếu khả dụng chỉ 3–3,5 giờ, chạy lại mô phỏng và xử lý rủi ro sớm, không cố nén các việc cùng người vào một thời điểm.

Giờ hiện tại là ước lượng nền, chưa phải giờ đã làm. Khi đã triển khai một phần, cần ước lượng phần còn lại và ghi rõ thay đổi; không lấy “Đang xử lý” mặc định là đã xong 50%. Rà tải mỗi ngày ngắn và tại M03; người đang rảnh hỗ trợ đầu việc đang chặn để giữ tải phù hợp; TV1 dự kiến nhỉnh hơn mỗi bạn khoảng 5,04%, không dồn mọi lỗi phát sinh cho nhóm trưởng.

## 7. Dùng Excel và báo cáo mô phỏng

- `KeHoachChiTiet`: dữ liệu việc, review, mục tiêu, FS, đầu vào nghiệm thu, phần chuẩn bị, lý do ưu tiên, song song, phương án khi trễ và hai ngày thực tế.
- `TongHopPhanCong`: công thức tổng hợp công sức; không sửa tay các ô kết quả. Ngày rà soát B2 chỉ dùng cho đếm quá hạn.
- `DieuPhoiTienDo`: trạng thái sẵn sàng cập nhật theo sheet chính; ngày dự báo/tải/kịch bản là **snapshot mô phỏng**, không tự xếp lại khi đổi giờ/ưu tiên/dependency. Đổi dependency thì cần đồng bộ cả cột readiness khi tái phát hành workbook.
- [Báo cáo phân tích lịch](../plan/SCHEDULE_ANALYSIS.md): kết quả chi tiết từ dữ liệu CSV và giả định khả dụng, gồm xong sớm, tăng giờ công và chờ bàn giao.

Sau khi đồng bộ Excel/CSV, có thể chạy:

```powershell
python scripts/analyze_plan.py
python scripts/analyze_plan.py --daily-hours 3.5
python scripts/analyze_plan.py --adjust HUB01=2 --output-dir plan/scenarios/hub_plus_2h
python scripts/analyze_plan.py --wait HUB01=1 --output-dir plan/scenarios/hub_wait_1day
```

Script không đổi Excel, trạng thái, ngày mục tiêu, commit hoặc push. Mô hình xếp lịch theo quy tắc ưu tiên và sức chứa, không chứng minh lịch tối ưu hay tính đường găng CPM. Cột dư địa chỉ đo khoảng còn đến mục tiêu của chính việc. Tăng giờ công khác chờ bàn giao: chờ có thể làm nhánh phụ thuộc trễ nhưng không tạo thêm giờ lao động. Kết quả là tình huống giả định, không được đưa vào chương kết quả demo như số liệu thực nghiệm hệ thống.
