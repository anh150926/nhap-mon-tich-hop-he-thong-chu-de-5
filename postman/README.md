# postman/

**Chủ trì:** TV3 (`DOC01`: khung biến & môi trường); TV1 (`E2EP`/`EXTP`/`FAILP`: collection P2P); TV2 (`E2EH`/`EXTH`/`FAILH`: collection Hub).

---

## Cấu trúc thư mục

```text
postman/
├── p2p.postman_collection.json            # Khung P2P (TV3 tạo khung biến; TV1 điền request/assertion)
├── hub.postman_collection.json            # Khung Hub (TV3 tạo khung biến; TV2 điền request/assertion)
├── environments/
│   ├── p2p_3app.postman_environment.json  # P2P, 3 app, Notification OFF
│   ├── p2p_4app.postman_environment.json  # P2P, 4 app, Notification ON
│   ├── hub_3app.postman_environment.json  # Hub, 3 app, Notification OFF
│   └── hub_4app.postman_environment.json  # Hub, 4 app, Notification ON
└── README.md
```

---

## Biến dùng chung trong khung (TV3 / DOC01)

Cả 2 collection khung và 4 environment mẫu đều đã khai báo sẵn:
- Base URLs: `academic_url` (`8001`), `lms_url` (`8002`), `finance_url` (`8003`), `notification_url` (`8004`), `hub_url` (`8000`)
- Biến định danh sự kiện: `event_id`
- Cờ cấu hình (trong environment): `arch` (`P2P` / `HUB`), `enable_notification` (`0` / `1`)

> Các biến environment chỉ dùng cho client Postman, không tự cấu hình server.

---

## Phần việc tiếp theo theo phân công

- **TV1 (`E2EP`, `EXTP`, `FAILP`):** Bổ sung folder, request và assertion vào `p2p.postman_collection.json` cho TC-01, TC-03, TC-06 và phần P2P của TC-09.
- **TV2 (`E2EH`, `EXTH`, `FAILH`):** Bổ sung folder, request và assertion vào `hub.postman_collection.json` cho TC-02, TC-04, TC-05, TC-07 và phần Hub của TC-09.

---

## Quy tắc sử dụng và thu bằng chứng

1. Import collection và 4 file environment tương ứng cấu hình cần test (`p2p_3app`, `p2p_4app`, `hub_3app`, `hub_4app`).
2. Chọn đúng environment ở góc trên phải Postman trước khi gửi request.
3. Export response thực tế vào `evidence/TC-NN/` — không ghi đè payload ví dụ thành kết quả thật.

Contract chính nằm ở [API_CONTRACT.md](../docs/API_CONTRACT.md).

## Bổ sung TV1 ngày 01/12 — folder smoke đã chạy

p2p.postman_collection.json hiện có folder Academic smoke với 7 request và post-response script, đã chạy Newman thật 7/7. Chỉ bao gồm Academic/LMS, trạng thái khi Finance chưa chạy, truy vấn ID, trùng và đầu vào sai; chưa kiểm tra hóa đơn hoặc Notification, chưa thay TC-01/03/06. Collection Hub của TV2 vẫn còn khung.

Biến smoke_event_id/smoke_registration_id thuộc collection, khác event_id trống của environment để tránh che ID mới. Dữ liệu mặc định SV005/THHT02/2026-2 phải chưa đăng ký ở lần bắt đầu; chạy lại sẽ 409 ở bước tạo mới. Đổi dữ liệu hoặc dùng DB kiểm thử sạch có kiểm soát. Environment Postman không nạp env server; đặt server bằng helper trong [hướng dẫn ghép nối](../docs/HUONG_DAN_GHEP_NOI.md).
