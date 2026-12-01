# TV1 — phần chuẩn bị demo và trả lời bảo vệ

**Kết quả rà soát mới nhất:** 162 test đạt; Newman baseline 20/20, EXTP 10/10, FAILP 8/8. Các số liệu/gói trước được giữ làm lịch sử; xem [biên bản rà soát](../../docs/RA_SOAT_TV1_20261201.md) để biết nguồn kiểm chứng mới.

Đây là đóng góp riêng cho TV2/QA01 và M06; chưa xác nhận người nào đã bảo vệ hoặc cài sạch. Có thể luyện ngay bằng test/GET của nhánh P2P.

1. Một đăng ký đi đâu? Caller→Academic kiểm tra danh mục, sinh hai UUID, lưu PENDING; P2P ánh xạ riêng LMS/Finance và Notification khi bật. Hub mode chỉ gửi event tới Hub, không tự giữ danh sách đích.
2. Vì sao 2/3 quan hệ P2P? Với một nguồn Academic, N ứng dụng có N−1 quan hệ gọi đến các đích. Caller, health, GET và response không cộng thêm. N=3→2, N=4→3; không dùng luồng này để chứng minh mạng đủ cặp.
3. Vì sao Hub có 3/4? Một quan hệ nguồn→Hub và N−1 quan hệ Hub→đích. Công thức là N trong mô hình này; không kết luận Hub luôn ít quan hệ hoặc luôn nhanh hơn.
4. Ai tính học phí? Finance tra giá theo học phần/kỳ và nhân credits. Academic/Hub không truyền amount hoặc unit_price để ép kết quả.
5. Notification xác nhận gì? Chỉ ghi nhận yêu cầu đăng ký, channel=mock/status=SIMULATED; không gửi email/SMS thật và không khẳng định hóa đơn đã thành công.
6. Finance dừng thì mất hết dữ liệu không? TC-06 cho Academic PARTIAL, LMS và Notification vẫn có bản ghi, Finance không có hóa đơn; không rollback phân tán. Xem [bằng chứng](../../evidence/tv1_final_review/20261201/extension/TC-06/case.json).
7. Bật Finance lại có đủ hóa đơn không? Không. Test khôi phục xác nhận invoices vẫn rỗng; POST đăng ký trùng trả 409, không phát lại. Gửi bù tự động không thuộc phạm vi hiện tại.
8. Vì sao chưa gọi exactly-once? Khóa cục bộ và chống lặp không tạo giao dịch phân tán; lỗi giữa lưu và gửi hoặc ghi kết quả có thể để PENDING/partial. DUP01 còn do TV3 chốt.
9. Thêm Notification sửa gì ở P2P? Hai tệp backend Academic, không đổi event schema hoặc nghiệp vụ đích; xem [patch](../../evidence/tv1_final_review/20261201/extension/integration_changes.patch). EXTH phải do TV2 đưa diff riêng, không đoán thay.
10. Đâu là điều chưa chốt? Review API/E2EP/EXTP/FAILP, E2E00 chung, baseline Hub/CMP01, báo cáo cuối và cài sạch/nộp. 162 test đạt không tự xác nhận các mốc đó.
