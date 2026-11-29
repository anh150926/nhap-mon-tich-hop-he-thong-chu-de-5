# Phân tích lịch, song song và tình huống thay đổi

**Đây là mô phỏng giả định, không phải kết quả triển khai hoặc ngày cam kết mới.**

Mốc tính từ 2026-11-29; giả định mỗi người có 4 giờ/ngày, kể cả thời gian review và họp. Chia ô 15 phút, tính cả cuối tuần; phải sửa giả định theo lịch học thực tế.

Ngày mục tiêu không khóa ngày bắt đầu. FS đủ thì được kéo việc lên sớm; nghiệm thu vẫn phải đủ đầu vào thật. Giờ chuẩn bị chỉ là phần được phép làm trước các đầu vào nghiệm thu; phần còn lại và review phải chờ đủ.

Bộ xếp lịch dùng quy tắc ưu tiên P0 rồi P1, ngày mục tiêu và mã việc để phá hòa; tính giới hạn người và review. Việc cá nhân được ngắt để review/họp rồi tiếp tục; M01/M06 họp chung liền mạch. M02/M03/M04/M05 là checklist từng người có thể làm ở thời điểm khác nhau, mốc chỉ xong khi cả ba hoàn tất. Kết quả là một lịch khả thi theo giả định, không chứng minh lịch tối ưu hay đường găng CPM. Thay quy tắc có thể cho lịch khác.

Dư địa dưới đây chỉ so với ngày mục tiêu của chính công việc, không phải độ dự trữ toàn mạng. Ngày cũ ADM01 đã qua nên có số âm; phải xác minh thực tế, không tự sửa lịch sử.

## Kiểm tra giả định khả dụng

| Giờ/người/ngày | HT cơ sở theo lịch heuristic |
| --- | --- |
| 3.5 | 2026-12-09 |
| 4.0 | 2026-12-07 |

Nếu lịch heuristic vượt mốc nội bộ, cần rà lại khả dụng, thứ tự thực hiện và phần hỗ trợ có thể tinh gọn. Kết quả này không chứng minh bài toán không có lịch tốt hơn; không tự dời hạn hoặc cắt yêu cầu đề.

## Dự báo cơ sở

| Mã | Chủ trì | Review | BĐ dự báo | HT dự báo | HT mục tiêu | Dư địa tới mục tiêu (giờ công) |
| --- | --- | --- | --- | --- | --- | --- |
| ADM01 | TV1 | TV2 | 2026-11-29 | 2026-11-29 | 2026-11-28 | -0.75 |
| M01 | ALL | ALL | 2026-11-29 | 2026-11-29 | 2026-11-29 | 2.75 |
| API01 | TV2 | TV3 | 2026-11-29 | 2026-11-29 | 2026-11-29 | 0.5 |
| CFG01 | TV1 | TV2 | 2026-11-29 | 2026-11-30 | 2026-11-29 | -1.75 |
| DAT01 | TV3 | TV2 | 2026-11-29 | 2026-11-30 | 2026-11-30 | 3.25 |
| DOC01 | TV3 | TV1 | 2026-11-29 | 2026-11-30 | 2026-11-30 | 2.25 |
| ACA01 | TV1 | TV3 | 2026-11-30 | 2026-12-01 | 2026-12-01 | 1.75 |
| LMS01 | TV2 | TV1 | 2026-11-30 | 2026-12-01 | 2026-12-01 | 1.75 |
| FIN01 | TV3 | TV2 | 2026-11-30 | 2026-12-01 | 2026-12-01 | 2.75 |
| NOT01 | TV3 | TV1 | 2026-12-02 | 2026-12-03 | 2026-12-01 | -5.75 |
| RUN01 | TV3 | TV2 | 2026-12-01 | 2026-12-01 | 2026-12-01 | 1.0 |
| M02 | ALL | ALL | 2026-12-03 | 2026-12-04 | 2026-12-01 | -8.25 |
| LOG01 | TV3 | TV2 | 2026-12-02 | 2026-12-03 | 2026-12-02 | -1.5 |
| E2E00 | TV3 | TV1 | 2026-12-01 | 2026-12-02 | 2026-12-02 | 3.0 |
| P2P01 | TV1 | TV2 | 2026-12-01 | 2026-12-02 | 2026-12-02 | 1.5 |
| HUB01 | TV2 | TV1 | 2026-12-01 | 2026-12-02 | 2026-12-02 | 2.5 |
| MAP01 | TV2 | TV3 | 2026-11-29 | 2026-12-02 | 2026-12-03 | 7.0 |
| CLI01 | TV1 | TV3 | 2026-12-02 | 2026-12-02 | 2026-12-03 | 4.25 |
| DUP01 | TV3 | TV2 | 2026-12-03 | 2026-12-04 | 2026-12-03 | -1.75 |
| E2EP | TV1 | TV3 | 2026-12-02 | 2026-12-03 | 2026-12-03 | 2.25 |
| E2EH | TV2 | TV3 | 2026-12-02 | 2026-12-03 | 2026-12-03 | 1.0 |
| M03 | ALL | ALL | 2026-12-03 | 2026-12-04 | 2026-12-03 | -0.75 |
| EXTP | TV1 | TV3 | 2026-12-03 | 2026-12-03 | 2026-12-04 | 4.0 |
| EXTH | TV2 | TV1 | 2026-12-03 | 2026-12-04 | 2026-12-04 | 2.25 |
| CMP01 | TV3 | TV1 | 2026-11-30 | 2026-12-04 | 2026-12-04 | 1.25 |
| M04 | ALL | ALL | 2026-12-04 | 2026-12-05 | 2026-12-04 | -0.75 |
| FAILP | TV1 | TV3 | 2026-12-04 | 2026-12-04 | 2026-12-05 | 4.0 |
| FAILH | TV2 | TV3 | 2026-12-04 | 2026-12-05 | 2026-12-05 | 3.25 |
| ENV01 | TV2 | TV3 | 2026-12-02 | 2026-12-05 | 2026-12-05 | 2.75 |
| GUIDE01 | TV3 | TV2 | 2026-12-04 | 2026-12-05 | 2026-12-05 | 1.75 |
| REP01 | TV1 | TV2 | 2026-11-29 | 2026-12-05 | 2026-12-06 | 6.5 |
| REP02 | TV2 | TV3 | 2026-12-02 | 2026-12-06 | 2026-12-06 | 3.75 |
| REP03 | TV3 | TV1 | 2026-12-05 | 2026-12-06 | 2026-12-06 | 1.0 |
| M05 | ALL | ALL | 2026-12-05 | 2026-12-05 | 2026-12-06 | 4.75 |
| FINAL01 | TV3 | TV1 | 2026-12-02 | 2026-12-07 | 2026-12-07 | 3.75 |
| QA01 | TV2 | TV1 | 2026-11-29 | 2026-12-06 | 2026-12-07 | 4.0 |
| PACK01 | TV1 | TV2 | 2026-12-07 | 2026-12-07 | 2026-12-07 | 1.5 |
| M06 | ALL | ALL | 2026-12-07 | 2026-12-07 | 2026-12-07 | 0.75 |
| SUB01 | TV1 | TV3 | 2026-12-07 | 2026-12-07 | 2026-12-08 | 4.0 |

## Tải từng ngày

| Ngày | Thành viên | Giờ chủ trì + review + họp |
| --- | --- | --- |
| 2026-11-29 | TV1 | 3.75 |
| 2026-11-29 | TV2 | 3.5 |
| 2026-11-29 | TV3 | 2.0 |
| 2026-11-30 | TV1 | 4.0 |
| 2026-11-30 | TV2 | 4.0 |
| 2026-11-30 | TV3 | 4.0 |
| 2026-12-01 | TV1 | 4.0 |
| 2026-12-01 | TV2 | 4.0 |
| 2026-12-01 | TV3 | 4.0 |
| 2026-12-02 | TV1 | 4.0 |
| 2026-12-02 | TV2 | 4.0 |
| 2026-12-02 | TV3 | 4.0 |
| 2026-12-03 | TV1 | 4.0 |
| 2026-12-03 | TV2 | 4.0 |
| 2026-12-03 | TV3 | 4.0 |
| 2026-12-04 | TV1 | 4.0 |
| 2026-12-04 | TV2 | 4.0 |
| 2026-12-04 | TV3 | 4.0 |
| 2026-12-05 | TV1 | 1.5 |
| 2026-12-05 | TV2 | 4.0 |
| 2026-12-05 | TV3 | 4.0 |
| 2026-12-06 | TV1 | 1.0 |
| 2026-12-06 | TV2 | 1.75 |
| 2026-12-06 | TV3 | 3.5 |
| 2026-12-07 | TV1 | 3.5 |
| 2026-12-07 | TV2 | 1.0 |
| 2026-12-07 | TV3 | 1.0 |

## Kịch bản hoàn thành sớm hoặc tăng công sức

Các ca đổi một ước lượng hoặc thời gian chờ bàn giao rồi xếp lại theo cùng quy tắc. Tăng 2 giờ công khác với bàn giao chậm 1 ngày; ca chờ bàn giao không cộng thêm giờ lao động, nhưng có thể đẩy việc phụ thuộc. Thay đổi ngày nộp còn phụ thuộc các nhánh và người thực hiện.

| Giả định | HT toàn bộ cơ sở | Chênh giờ công trên trục lịch | M03 / M04 / M05 / M06 |
| --- | --- | --- | --- |
| Hoàn thành Notification sớm hơn 0,5 giờ | 2026-12-07 | -0.5 | 2026-12-04 / 2026-12-05 / 2026-12-05 / 2026-12-07 |
| Hub Core tăng 2 giờ công | 2026-12-08 | 0.25 | 2026-12-04 / 2026-12-05 / 2026-12-05 / 2026-12-07 |
| Finance tăng 1 giờ công | 2026-12-08 | 1.0 | 2026-12-04 / 2026-12-05 / 2026-12-06 / 2026-12-08 |
| Fixture E2E tăng 1 giờ công | 2026-12-08 | 1.0 | 2026-12-04 / 2026-12-05 / 2026-12-06 / 2026-12-08 |
| Contract tăng 1 giờ công | 2026-12-08 | 1.0 | 2026-12-04 / 2026-12-05 / 2026-12-06 / 2026-12-08 |
| Hub bàn giao chậm thêm 1 ngày | 2026-12-07 | 0.0 | 2026-12-04 / 2026-12-05 / 2026-12-06 / 2026-12-07 |

Chênh trên trục lịch dùng cửa sổ làm việc giả định của nhóm; không phải số giờ công tăng của cả nhóm. Số âm nghĩa lịch heuristic mới kết thúc sớm hơn. Không suy ra công việc trễ bất kỳ đều làm toàn dự án trễ tương ứng.

## Quy tắc cập nhật

1. Hoàn thành sớm: giữ ngày mục tiêu để đối chiếu, điền ngày thực tế và bằng chứng, reviewer xác nhận rồi mới đánh dấu Hoàn thành. Bàn giao đầu vào ngay; người nhận chỉ kéo việc lên khi có thời gian trống.
2. Có nguy cơ trễ: báo trong ngày cùng phần còn lại/việc bị chặn; cập nhật dự báo trong Ghi chú, xem các quan hệ FS và đầu vào nghiệm thu. Không dời mọi đầu việc theo cùng số ngày.
3. Trong khi chờ: làm gói độc lập hoặc phần chuẩn bị đã ghi; dùng stub chỉ cho phát triển/unit test, không dùng làm bằng chứng tích hợp thật.
4. Nếu một việc đang chặn ca nghiệm thu hoặc sắp tiêu hết dư địa, tạm nâng P1 lên P0; người rảnh hỗ trợ review/test hoặc nhận một phần được bàn giao rõ. Một tệp vẫn có một người chịu trách nhiệm.
5. Không chạy hai công việc cần cùng một người trong cùng thời gian. Các ca lỗi chỉ song song khi có cụm/cổng/DB riêng; trên một cụm thì chạy lần lượt.
6. Cắt OPT01 trước nếu có nguy cơ chậm. Không cắt hai kiến trúc, mở rộng, lỗi Hub, bằng chứng hoặc bước chạy bản giải nén. Không tự dời hạn giảng viên.

## Chạy lại mô phỏng

Sau khi đồng bộ thay đổi từ Excel sang CSV, chạy tại thư mục dự án:

```powershell
python scripts/analyze_plan.py
python scripts/analyze_plan.py --daily-hours 3.5
python scripts/analyze_plan.py --adjust HUB01=2 --output-dir plan/scenarios/hub_plus_2h
python scripts/analyze_plan.py --wait HUB01=1 --output-dir plan/scenarios/hub_wait_1day
```

Script chỉ đọc CSV và ghi báo cáo JSON/Markdown ở thư mục chỉ định; không đổi Excel, target, trạng thái, commit hoặc push. Sheet điều phối trong Excel là ảnh chụp phân tích tại lần phát hành tài liệu; nếu đổi đầu vào phải chạy lại báo cáo, không coi snapshot cũ là dự báo mới.

Giá trị --adjust là số giờ tăng/giảm để thử giả định, không tự ghi thành giờ thực tế. Giờ chủ trì/review được giữ làm ước lượng nền; nếu có tiến độ thực tế một phần, người phụ trách phải ước lượng phần còn lại trước khi dùng kết quả làm dự báo.
