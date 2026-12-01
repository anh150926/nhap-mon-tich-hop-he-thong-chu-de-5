# docs/diagrams

**Chủ trì:** TV1: P2P; TV2: Hub; TV3: sequence. **Mã việc:** REP01, REP02, REP03.

TV1 đã tạo hai sơ đồ gốc cùng nguồn Mermaid, SVG vector và PNG ngày 01/12/2026:

| Tệp gốc | Nội dung | Trạng thái |
|---|---|---|
| arch_p2p_3app.mmd | Academic gọi trực tiếp LMS/Finance; cổng và endpoint khớp client baseline | Finance còn chờ FIN01; chưa xác nhận ba app SUCCESS |
| arch_p2p_4app_design.mmd | Dự kiến thêm Academic→Notification sau baseline | Thiết kế chuẩn bị REP01; chưa triển khai EXTP, chưa đạt TC-03 |

Tệp .svg và .png có cùng tên gốc. Mũi tên là request nghiệp vụ; không vẽ response thành quan hệ mới. DB nằm trong từng thành phần, không phải DB chung. Nét đứt/nhãn ở Finance/Notification cho biết còn chờ triển khai/nghiệm thu.

`render_p2p.py` dùng một mô hình để ghi Mermaid và vẽ SVG/PNG bằng Python + Pillow (công cụ tác giả, không phải dependency backend). Chạy `python docs/diagrams/render_p2p.py` trên máy có Pillow và Arial hoặc DejaVu Sans. Đây là sơ đồ do nhóm dựng, không sao chép hình từ tài liệu ngoài. Nếu sửa Mermaid riêng, cần dựng lại các bản ảnh tương ứng trước ghép báo cáo.

Sơ đồ Hub và sequence do TV2/TV3 bàn giao riêng. Trước chốt báo cáo, đối chiếu sơ đồ cuối với baseline/diff mở rộng và kết quả CMP01.

Các tệp khung không chứng minh đầu việc đã hoàn thành. Contract chính nằm ở [API_CONTRACT.md](../../docs/API_CONTRACT.md).

## Hình đã chạy kiểm tra kỹ thuật

arch_p2p_3app_verified và arch_p2p_4app_verified có đủ .mmd/.svg/.png, sinh bằng render_p2p.py. Hình cũ _design giữ làm lịch sử thiết kế. Hình mới khớp TC-01/03 và 2/3 quan hệ chuyển tiếp; dùng cổng mặc định khi trình bày, các test thực tế dùng cổng tạm trong run.json. Reviewer và M03/M04 vẫn chờ xác nhận.
