# TV1 — triển khai P2P để ghép chương 4

> Lượt rà soát công cụ mới: 193 test/sáu ca HTTP thật đạt; xem [biên bản](../../docs/RA_SOAT_BO_SUNG_TV1_20261202.md). Số 180/162 trước đó thuộc các lượt lịch sử, không sửa bằng chứng cũ.

> Phần TV1 đã chốt kỹ thuật ngày 02/12; không cần ký hình thức. Hub4/EXTH đã có bằng chứng riêng sau PR #22; CMP01 đã review đạt qua bốn cấu hình ngày 03/12. Xem [quyết định](../../docs/CHOT_KY_THUAT_TV1.md).

**Bàn giao TV1 đến 06/12, cập nhật thực tế 02/12/2026.** Code nền hiện tại đã merge; hồ sơ M03 đã được người dùng commit ở 6c90967. Nội dung gói TV1 mới để chưa commit/push.

Hai baseline và P2P mở rộng đã kiểm tra. Suite merge 180 test/50 Newman đạt; lượt venv mới 180 test và sáu ca HTTP đạt. [Lượt sạch](../../evidence/tv1_until_0612_20261202/clean_run/run.json). Gói 162 test ngày 01/12 giữ làm lịch sử; không thay số liệu của lượt cũ thành số mới.

Nguồn P2P trước EXTP giữ [snapshot gốc](../../evidence/baseline_3app/p2p/20261201_tv1/run.json). Hub trước EXTH ở [78716ca](../../evidence/baseline_3app/hub/20261202_merged/baseline.json). TV2 ghép chương 4 từ phần P2P này; CMP01 đã review bốn cấu hình; EXTH đã ghép qua PR #22, không suy diff Hub từ P2P.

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

Newman của bản merge: baseline P2P 20/20, EXTP 10/10, FAILP 8/8; Hub baseline 12/12. Runner chung đã kiểm tra start/stop/reset. Lượt venv mới kiểm tra lại TC-06 và các baseline ở [evidence/tv1_until_0612_20261202](../../evidence/tv1_until_0612_20261202/clean_run/run.json), không thay xác nhận reviewer hay ba máy của M05.

## Sơ đồ và phạm vi thay đổi

![P2P ba ứng dụng đã chạy](../../docs/diagrams/arch_p2p_3app_verified.png)

![P2P bốn ứng dụng đã chạy](../../docs/diagrams/arch_p2p_4app_verified.png)

P2P một nguồn có 2→3 quan hệ khi thêm Notification; không cộng caller/health/GET/response. [Bảng diff](../../docs/P2P_VS_HUB_CHANGE_DIFF.md) và patch trong gói sau ghi đúng 2 tệp backend Academic thay đổi; schema event, Finance/LMS/Notification/Hub không đổi. Tách test/harness/Postman và công cụ PACK01 khỏi backend tích hợp để tránh suy sai chi phí.

Chương 1–2 và hai sơ đồ là phần TV1; TV2 ghép chương 4 và dữ liệu Hub, TV3/CMP01 đối soát hai kiến trúc. Không kết luận Hub ít quan hệ/nhanh hơn từ các ca P2P này. Notification là bước bắt buộc, OPT01 mới là tùy chọn; tối đa ba đích ở cấu hình bốn app.
