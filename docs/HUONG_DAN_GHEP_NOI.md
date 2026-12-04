# Ghép nối Academic, LMS, Finance và Hub

Cập nhật 04/12/2026, theo [API contract hiện hành](API_CONTRACT.md). Academic/common/client, LMS, Finance, Notification, Hub/logger và runner đã có code/test. Kết quả và giới hạn: [hồ sơ hiện hành 04/12](../evidence/tv1_ready_20261204/README.md).

| Profile | Cấu hình | Trạng thái |
|---|---|---|
| p2p_3app | ARCH=P2P, ENABLE_NOTIFICATION=0 | Baseline ba ứng dụng đã kiểm chứng |
| hub_3app | ARCH=HUB, ENABLE_NOTIFICATION=0 | Baseline qua Hub và log SQLite đã kiểm chứng |
| p2p_4app | ARCH=P2P, ENABLE_NOTIFICATION=1 | Notification và ca Finance dừng đã kiểm chứng |
| hub_4app | ARCH=HUB, ENABLE_NOTIFICATION=1 | EXTH/TC-04 đã kiểm chứng sau PR #22; có ba đích và ba delivery log |

## Cấu hình khi chạy từng terminal

Dot-source cùng profile trong từng terminal trước khi khởi động service:

```powershell
. ./common/Set-DemoProfile.ps1 -Profile p2p_3app
```

Đổi profile thành `hub_3app`, `p2p_4app` hoặc `hub_4app` khi cần. Helper đặt URL và alias `*_URL`/`*_BASE_URL`, thư mục dữ liệu, các DB path và timeout; chỉ nạp môi trường, không start/stop/reset. Cấu hình đọc từ môi trường, `.env` không tự nạp.

| Dịch vụ | Lệnh chạy trong terminal đã nạp profile |
|---|---|
| Academic | `./.venv/Scripts/python.exe -m uvicorn services.academic.app:app --host 127.0.0.1 --port 8001` |
| LMS | `./.venv/Scripts/python.exe -m uvicorn services.lms.app:app --host 127.0.0.1 --port 8002` |
| Finance | `./.venv/Scripts/python.exe -m uvicorn services.finance.app:create_app --factory --host 127.0.0.1 --port 8003` |
| Notification, P2P/Hub 4-app | `./.venv/Scripts/python.exe -m uvicorn services.notification.app:app --host 127.0.0.1 --port 8004` |
| Hub, Hub 3-app/4-app | `./.venv/Scripts/python.exe -m uvicorn hub.app:app --host 127.0.0.1 --port 8000` |

Các cổng trên là mặc định. Dùng runner khi cần cụm có cổng/runtime tách biệt; không trộn server chạy thủ công với runner trên cùng cổng.

## Chạy bằng runner đã ghép

```powershell
./.venv/Scripts/python.exe scripts/run_scenarios.py --profile both
./.venv/Scripts/python.exe scripts/run_scenarios.py --profile p2p_4app
```

Scenarios tạo cụm tạm, gửi đăng ký thật, kiểm tra LMS/Finance và Notification khi bật, dừng/reset và ghi bằng chứng. E2E00 đã hoạt động; [chi tiết fixture](E2E00.md). Các ca lỗi phải dùng cụm riêng hoặc chạy tuần tự.

## Payload và kết quả

Gửi `data/examples/registration_request.json` đến Academic `POST /registrations`. Academic tự sinh ID; các dịch vụ nhận cùng `registration_id`/`event_id`. Đăng ký mới đủ đích trả 201/SUCCESS; Finance lỗi ở P2P 4-app trả 200/PARTIAL nhưng LMS/Notification vẫn nhận. Sai đầu vào trả 422; trùng SV/môn/kỳ trả 409 và không gửi lại.

Đọc dữ liệu qua API của từng ứng dụng, không đọc chéo DB. `data/examples` là mẫu contract, không phải bằng chứng chạy thật. Snapshot baseline và diff P2P nằm trong [hồ sơ TC-01](../evidence/TC-01/case.md), [TC-03](../evidence/TC-03/case.md), [TC-06](../evidence/TC-06/case.md) và [baseline Hub](../evidence/TC-02/case.md).

## Postman và công việc tiếp theo

Chỉ chạy folder phù hợp trên profile sạch; xem [hướng dẫn Postman](../postman/README.md). Không chạy toàn collection để thay việc bật/tắt dịch vụ giữa các ca.

CMP01 đã review đạt qua đủ bốn cấu hình. FAILH, môi trường/hướng dẫn bàn giao cuối và báo cáo còn thiếu tiếp tục do TV2/TV3 thực hiện theo kế hoạch. Baseline đã có không cần làm lại; EXTH/TC-04 đã đạt; FAILH và M05 chỉ chốt khi đủ sản phẩm tương ứng. Xem [đầu vào còn chờ](BAN_GIAO_CHO_TV2_TV3.md).
