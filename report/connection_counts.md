# Số quan hệ tích hợp và POST nghiệp vụ

TV3 / REP03. Đếm cạnh gọi nghiệp vụ nội bộ trong một đăng ký; POST nghiệp vụ là một lần gửi trên cạnh. Không cộng request ngoài vào Academic, health, GET đối soát, runner/reset hoặc TCP nền.

| Bản demo | Quan hệ P2P | Quan hệ Hub | POST nội bộ P2P / giao dịch thành công | POST nội bộ Hub / giao dịch thành công | Bằng chứng |
|---|---:|---:|---:|---:|---|
| 3 app (Academic, LMS, Finance) | 2 | 3 | 2 | 3 | [TC-01](../evidence/TC-01/case.md), [TC-02](../evidence/TC-02/case.md) |
| 4 app (thêm Notification) | 3 | 4 | 3 | 4 | [TC-03](../evidence/TC-03/case.md), [TC-04](../evidence/TC-04/case.md) |

## Phân rã

- P2P 3-app: Academic→LMS, Academic→Finance.
- Hub 3-app: Academic→Hub, Hub→LMS, Hub→Finance.
- P2P 4-app: thêm Academic→Notification.
- Hub 4-app: thêm Hub→Notification.

Client/route và delivery TC-01–04 là nguồn đối chiếu. Hub delivery log chỉ đếm POST Hub→đích: 2 ở 3-app, 3 ở 4-app. POST Academic→Hub là quan hệ/lượt POST nghiệp vụ, nhưng không nằm trong downstream deliveries.

Đây là số lần gọi trên một luồng thành công, không phải tổng request test run. Ca lỗi vẫn thử trên cạnh lỗi; không retry tự động. Công thức đủ cặp N×(N−1)/2 không áp dụng cho demo một nguồn Academic; xem [API contract](../docs/API_CONTRACT.md) và [test matrix](../docs/TEST_MATRIX.md).
