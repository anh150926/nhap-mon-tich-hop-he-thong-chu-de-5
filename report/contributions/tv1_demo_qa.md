# TV1 — phần chuẩn bị demo và trả lời bảo vệ

> Cập nhật QA01 ngày 04/12 sau khi nhận bàn giao TV2: FAILH Hub4 và REP03 đã ghép; tài liệu QA01 đã được [TV1 review](../../docs/REVIEW_QA01_TV1_20261204.md). Các ghi chú ngày 02/12 bên dưới là lịch sử. M05/M06, FINAL01/PDF và gói cuối vẫn cần đầu vào/kiểm chứng tương ứng; không suy ra từ số test của một máy.

> Lượt rà soát công cụ mới: 193 test/sáu ca HTTP thật đạt; xem [biên bản](../../docs/RA_SOAT_BO_SUNG_TV1_20261202.md). Số 180/162 trước đó thuộc các lượt lịch sử, không sửa bằng chứng cũ.

**Bản cập nhật TV1 02/12/2026:** 180 test ở bản merge và venv mới; bản merge có 50 assertion Newman đạt. [Bàn giao đến 06/12](../../docs/TV1_DEN_0612.md); số liệu 162 ngày 01/12 là lịch sử.

Đây là đóng góp riêng cho TV2/QA01 và M06; chưa xác nhận người nào đã bảo vệ hoặc cài sạch. Có thể luyện ngay bằng test/GET của nhánh P2P.

1. Một đăng ký đi đâu? Caller→Academic kiểm tra danh mục, sinh hai UUID, lưu PENDING; P2P ánh xạ riêng LMS/Finance và Notification khi bật. Hub mode chỉ gửi event tới Hub, không tự giữ danh sách đích.
2. Vì sao 2/3 quan hệ P2P? Với một nguồn Academic, N ứng dụng có N−1 quan hệ gọi đến các đích. Caller, health, GET và response không cộng thêm. N=3→2, N=4→3; không dùng luồng này để chứng minh mạng đủ cặp.
3. Vì sao Hub có 3/4? Một quan hệ nguồn→Hub và N−1 quan hệ Hub→đích. Công thức là N trong mô hình này; không kết luận Hub luôn ít quan hệ hoặc luôn nhanh hơn.
4. Ai tính học phí? Finance tra giá theo học phần/kỳ và nhân credits. Academic/Hub không truyền amount hoặc unit_price để ép kết quả.
5. Notification xác nhận gì? Chỉ ghi nhận yêu cầu đăng ký, channel=mock/status=SIMULATED; không gửi email/SMS thật và không khẳng định hóa đơn đã thành công.
6. Finance dừng thì mất hết dữ liệu không? TC-06 cho Academic PARTIAL, LMS và Notification vẫn có bản ghi, Finance không có hóa đơn; không rollback phân tán. Xem [bằng chứng](../../evidence/tv1_final_review/20261201/extension/TC-06/case.json).
7. Bật Finance lại có đủ hóa đơn không? Không. Test khôi phục xác nhận invoices vẫn rỗng; POST đăng ký trùng trả 409, không phát lại. Gửi bù tự động không thuộc phạm vi hiện tại.
8. Vì sao chưa gọi exactly-once? Khóa cục bộ và chống lặp không tạo giao dịch phân tán; lỗi giữa lưu và gửi hoặc ghi kết quả có thể để PENDING/partial. DUP01 đã có kiểm tra cả ba đích, reviewer theo kế hoạch là TV2; không suy ra exactly-once.
9. Thêm Notification sửa gì ở P2P? Hai tệp backend Academic, không đổi event schema hoặc nghiệp vụ đích; xem [patch](../../evidence/tv1_final_review/20261201/extension/integration_changes.patch). EXTH phải do TV2 đưa diff riêng, không đoán thay.
10. Đâu là điều chưa chốt? M05 toàn nhóm, FINAL01/PDF và gói cuối còn chờ. FAILH bốn app, REP03 và tài liệu QA01 đã ghép; TV1 đã review tài liệu QA01, CMP01 đã đối soát bốn cấu hình và review đạt. Phần TV1 đã được chốt kỹ thuật theo ủy quyền ngày 02/12; thủ tục Form/chữ ký không phải cổng chặn. Hub4 có bằng chứng riêng; venv mới trên một máy không chứng minh ba thành viên đã tự chạy.


## Chuẩn bị cá nhân đến 08/12

Đây là kịch bản tự luyện của TV1 cho QA01/M06, không ghi là ba thành viên đã bảo vệ. Dùng bốn cấu hình hiện có; Hub4/EXTH có TC-04, FAILH Hub4 đã có TC-05/07. Xem lệnh Hub4 mới ở [QA01](../../docs/QA_BAO_VE.md); công cụ TV1 bên dưới vẫn giữ ca Hub baseline riêng và không thay TC-05/07 bốn app.

| Bước | Thực hiện / Nội dung giải thích | Kết quả cần đối chiếu |
|---|---|---|
| 1 | Chạy scenarios --profile both | P2P3/Hub3 cùng nghiệp vụ; hai ID nối dữ liệu, học phí do Finance tính |
| 2 | Chạy scenarios --profile p2p_4app | Notification SIMULATED; P2P có ba quan hệ, không cộng GET/health |
| 3 | Dùng ca Finance-down trong verify_tv1_delivery | PARTIAL, LMS/Notification thành công; bật Finance không tự gửi bù |
| 4 | Dùng ca Hub baseline-down trong verify_tv1_delivery | 503/FAILED; đích vẫn health, không có bản ghi mới; đây là baseline, chưa thay FAILH bốn app |
| 5 | Mở snapshot/diff và hai sơ đồ verified | Giải thích phần client đổi và giới hạn phạm vi kết luận; không suy số liệu Hub4 |
| 6 | Mở manifest ZIP và kết quả verify_package | Đúng gói/đúng hash, cài và chạy được từ bản giải nén; draft chưa phải bản nộp |

```powershell
./.venv/Scripts/python.exe scripts/run_scenarios.py --profile both
./.venv/Scripts/python.exe scripts/run_scenarios.py --profile p2p_4app
./.venv/Scripts/python.exe tools/verify_tv1_delivery.py --output evidence/tv1_tu_luyen_moi
```

Mỗi lần dùng output mới; không chạy các cụm dùng chung cổng/DB đồng thời. Các lệnh verify tự điều khiển ca lỗi trong cụm tạm, không tắt dịch vụ demo đang dùng. Khi TV2/TV3 bàn giao QA/báo cáo, đối chiếu lại bốn checklist trong [TV1 đến 08/12](../../docs/TV1_DEN_0812.md) rồi mới chốt review tương ứng.
