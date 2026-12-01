# TV1 — triển khai P2P để ghép chương 4

**Kết quả rà soát mới nhất:** 162 test đạt; Newman baseline 20/20, EXTP 10/10, FAILP 8/8. Các số liệu/gói trước được giữ làm lịch sử; xem [biên bản rà soát](../../docs/RA_SOAT_TV1_20261201.md) để biết nguồn kiểm chứng mới.

Nguồn nền 506876d + thay đổi TV1 chưa commit. Baseline ba app được đóng băng trước EXTP; source snapshot/hash, thời điểm, môi trường và kết quả ở [baseline trước](../../evidence/baseline_3app/p2p/20261201_tv1/run.json) và [bản mở rộng](../../evidence/tv1_final_review/20261201/extension/run.json). Reviewer chưa xác nhận; không suy kết quả Hub từ P2P.

## Trình tự và quyền dữ liệu

Academic kiểm tra student_id/course_code/semester và danh mục; sinh event_id/registration_id, lưu event snapshot/PENDING rồi mới gửi HTTP. Cùng SV/môn/kỳ trả 409, không dispatch lần nữa. Mỗi ứng dụng có DB riêng; đối soát bằng GET, không đọc chéo DB. Academic không đọc đơn giá để quyết định học kỳ hoặc học phí.

## Mapping do Academic sở hữu

| Event | LMS | Finance | Notification sau EXTP |
|---|---|---|---|
| Hai ID | Giữ nguyên | Giữ nguyên | Giữ nguyên |
| student_id | learner_code | payer_id | Không gửi |
| course_code | class_id | course_ref | Dùng tạo content |
| student_name | full_name | Không gửi | Không cần |
| credits | Không gửi | credits | Không gửi |
| semester | semester | semester | Dùng tạo content |
| notification_recipient | Không gửi | Không gửi | recipient |

Adapter P2P độc lập mapper Hub. ENABLE_NOTIFICATION=0 chỉ gọi LMS/Finance; =1 thêm /notify với channel=mock. Content chỉ ghi đã nhận yêu cầu, không đọc hóa đơn/giá để quyết định gửi.

## ACK, lỗi và trạng thái

HTTP client không retry POST hoặc theo redirect. Mỗi đích có try/catch và delivery riêng; ACK 2xx phải có hai ID đúng, ID kết quả không rỗng và status ENROLLED/CREATED/SIMULATED tương ứng. ACK sai là INVALID_RESPONSE; lỗi không có response giữ http_status=null. Không bỏ các đích còn lại khi Finance lỗi.

SUCCESS của đăng ký mới → 201; PARTIAL → 200; tất cả đích lỗi → 502. Academic lưu deliveries trước trả response. Không rollback/replay tự động. Hub client vẫn chỉ gửi một event; không import P2P, không đọc URL đích hoặc giữ danh sách route. Hub không truy cập được → 503/FAILED, không tạo kết quả đích giả.

## Bằng chứng P2P đã chạy

| Ca | Kết quả kỹ thuật | Bằng chứng |
|---|---|---|
| TC-01 | Ba học phần tạo ghi danh/hóa đơn đúng; 1500000/2200000 VND | Baseline trước |
| TC-09/P2P | 422 sai, 409 trùng, dữ liệu đích không tăng | Baseline trước |
| TC-03 | Ba deliveries SUCCESS, thông báo đúng người/ID/content, SIMULATED | [Case](../../evidence/tv1_final_review/20261201/extension/TC-03/case.json) |
| TC-06 | Finance dừng → PARTIAL; LMS/Notification thành công; khôi phục không tự tạo hóa đơn | [Case](../../evidence/tv1_final_review/20261201/extension/TC-06/case.json) |

Suite sau mở rộng có 162 test đạt; Newman EXTP 10/10 và FAILP 8/8. Các con số này là kiểm tra kỹ thuật và có source snapshot; không thay review hay cài sạch ba máy. Helper test P2P có process/port/DB riêng, chưa nghiệm thu runner chung TV3.

## Sơ đồ và phạm vi thay đổi

![P2P ba ứng dụng đã chạy](../../docs/diagrams/arch_p2p_3app_verified.png)

![P2P bốn ứng dụng đã chạy](../../docs/diagrams/arch_p2p_4app_verified.png)

P2P một nguồn có 2→3 quan hệ khi thêm Notification; không cộng caller/health/GET/response. [Bảng diff](../../docs/P2P_VS_HUB_CHANGE_DIFF.md) và patch trong gói sau ghi đúng 2 tệp backend Academic thay đổi; schema event, Finance/LMS/Notification/Hub không đổi. Tách test/harness/Postman và công cụ PACK01 khỏi backend tích hợp để tránh suy sai chi phí.

Chương 1–2 và hai sơ đồ là phần TV1; TV2 ghép chương 4 và dữ liệu Hub, TV3/CMP01 đối soát hai kiến trúc. Không kết luận Hub ít quan hệ/nhanh hơn từ các ca P2P này. Notification là bước bắt buộc, OPT01 mới là tùy chọn; tối đa ba đích ở cấu hình bốn app.
