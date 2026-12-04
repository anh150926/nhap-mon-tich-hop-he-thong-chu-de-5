# Sơ đồ kiến trúc Hub-and-Spoke (ARCH=HUB)

**Phạm vi:** Baseline 3 ứng dụng (`Academic`, `LMS`, `Finance`) qua `Integration Hub` và nhánh mở rộng 4 ứng dụng (`Notification`, nét đứt khi bật `ENABLE_NOTIFICATION=1`).

```mermaid
flowchart LR
    Client([Client / Postman])

    subgraph ACA[Academic Service :8001]
        A_API[POST /registrations<br/>Validation & UUID]
        A_DB[(academic.db<br/>PENDING / Status)]
        A_CLI[hub_client.py<br/>Timeout: 8s]
        A_API --> A_DB
        A_API --> A_CLI
    end

    subgraph HUB[Integration Hub :8000]
        H_API[POST /events/register]
        H_CFG[hub/routes.json<br/>hub/transformers.py]
        H_RTR[hub/router.py<br/>Timeout: 2s/đích & ACK]
        H_LOG[(hub_logs.db<br/>hub/logger.py)]
        H_API --> H_CFG --> H_RTR
        H_RTR --> H_LOG
    end

    subgraph TARGETS[Các dịch vụ đích độc lập]
        direction TB
        subgraph LMS[LMS Service :8002]
            L_API[POST /enrollments] --> L_DB[(lms.db)]
        end
        subgraph FIN[Finance Service :8003]
            F_API[POST /invoices<br/>Tính học phí VND] --> F_DB[(finance.db)]
        end
        subgraph NOTI[Notification Service :8004 - Mở rộng]
            N_API[POST /notify<br/>ENABLE_NOTIFICATION=1] --> N_DB[(notification.db)]
        end
    end

    Client -->|student_id, course_code, semester| A_API
    A_CLI -->|Canonical Event<br/>COURSE_REGISTERED| H_API
    H_RTR -->|learner_code, class_id| L_API
    H_RTR -->|payer_id, course_ref, credits| F_API
    H_RTR -.->|recipient, channel, content| N_API
```

## Ghi chú kiến trúc

Hình này giữ snapshot thiết kế trước EXTH, nên Notification dùng nét đứt. Từ PR #22 ngày 03/12, code đã có route/mapper/ACK Notification và TC-04/Hub4 đạt; ảnh SVG/PNG đi cùng vẫn mô tả snapshot cũ. Hai ID được giữ trong mọi payload đích; semester được dùng để tạo content, không gửi trường semester tới /notify.
* **Tách rời phụ thuộc (Decoupling):** `Academic` chỉ biết `HUB_URL` (`:8000`), không chứa URL hay mã ánh xạ của `LMS`, `Finance`, `Notification`.
* **Sở hữu dữ liệu riêng:** Mỗi dịch vụ dùng tệp SQLite độc lập trong `runtime/hub_3app/` hoặc `runtime/hub_4app/`; không truy cập chéo DB.
* **Mở rộng 4 ứng dụng (nét đứt):** Khi bật `Notification`, chỉ bổ sung cấu hình/mapper ở `Integration Hub`, giữ nguyên mã nguồn `Academic`.