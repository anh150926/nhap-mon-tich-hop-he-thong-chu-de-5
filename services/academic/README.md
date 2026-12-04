# Academic — TV1

ACA01, P2P01 và CLI01 đã Hoàn thành theo [quyết định chốt](../../docs/CHOT_KY_THUAT_TV1.md). DB riêng, tự sinh UUID, không tính học phí và không đọc DB các dịch vụ khác.

- `GET /health`: trạng thái dịch vụ và ARCH.
- `POST /registrations`: chỉ nhận student_id/course_code/semester. Kiểm tra danh mục, lưu PENDING rồi gửi tích hợp; 201/SUCCESS, 200/PARTIAL, 502/FAILED; Hub không kết nối được/hết thời gian chờ trả 503/FAILED.
- `GET /registrations?event_id=...&registration_id=...`: trả items, có event gốc và kết quả từng đích.
- Đăng ký trùng cùng SV/môn/kỳ trả 409/REGISTRATION_EXISTS kèm ID cũ, không gửi lại. Sai dữ liệu trả 422/VALIDATION_ERROR, không tạo đăng ký hay gọi đích.

Startup nhập trường students/courses của seed vào catalog Academic. Danh mục kỳ học độc lập qua ACADEMIC_SEMESTERS, mặc định 2026-1 và 2026-2. Baseline cho phép mọi học phần trong danh mục ở mỗi kỳ này; không xử lý lịch mở lớp. Bảng tuition_rates không được Academic đọc để quyết định kỳ/tính tiền. Event đã lưu giữ snapshot tên/tín chỉ/người nhận tại lúc đăng ký, không đổi theo seed sau này.

Chạy từ thư mục dự án trong PowerShell:

```powershell
$env:ARCH = 'P2P'
$env:ENABLE_NOTIFICATION = '0'
./.venv/Scripts/python.exe -m uvicorn services.academic.app:app --host 127.0.0.1 --port 8001
```

Đổi ARCH sang HUB và khởi động Hub ở terminal riêng để dùng đường Hub. Cấu hình đọc lúc tạo app; đổi môi trường thì khởi động lại app. Các biến và alias xem common/README.md. Đây là app thật; nếu đích chưa chạy thì trả kết quả lỗi thực tế, không giả SUCCESS. Chạy test API bằng TestClient cần dùng `with TestClient(create_app(...))` để startup nạp catalog.

Ở ARCH=HUB, app chỉ nạp Hub client khi dispatch và không đọc URL đích. Client Hub chỉ kiểm tra envelope/deliveries và tổng hợp trạng thái, không giữ danh sách route/cờ bật Notification. Điều kiện đủ các đích nghiệp vụ được kiểm tra phía Hub/E2E; thay route ở Hub không yêu cầu sửa danh sách target tại Academic.

Kiểm tra:

```powershell
./.venv/Scripts/python.exe -m pytest tests/test_academic.py tests/test_p2p_client.py tests/test_hub_client.py tests/test_academic_http.py -q
```

EXTP đã thêm adapter /notify sau baseline đóng băng. ARCH=P2P và ENABLE_NOTIFICATION=1 gọi thêm Notification mock, kiểm tra notification_id/SIMULATED. Event gốc và công thức Finance không đổi; nội dung chỉ nói đã nhận yêu cầu. EXTP/FAILP đã chốt kỹ thuật; bằng chứng gốc ở evidence/p2p_extension/20261201_tv1 và evidence/tv1_final_review/20261201/extension. E2EP có sáu ca HTTP ba app tại tests/test_e2e_p2p.py và baseline đóng băng ở evidence/baseline_3app/p2p/20261201_tv1. Fixture E2E00 và baseline E2EH đã được ghép/kiểm chứng; Hub 4-app/EXTH đã có bằng chứng TC-04; ca lỗi Hub4 còn chờ FAILH. Khi Finance/Hub ngừng rồi chạy lại không có tự động gửi bù. Crash giữa lưu PENDING và lưu kết quả có thể để lại PENDING; không có replay tự động.
