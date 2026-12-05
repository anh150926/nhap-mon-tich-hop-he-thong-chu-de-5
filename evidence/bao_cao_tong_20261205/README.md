# Hồ sơ dùng trong báo cáo tổng ngày 05/12/2026

pytest.xml là bản sao nguyên vẹn của JUnit tạo trong lượt merge/đồng bộ code, chạy trên commit 798cc5ea82d5a6f0c3ed9a15a6a06acedb2ce361. run.json lưu phạm vi và môi trường. Có 282 test, 0 failure/error/skip. Console pytest báo 178,96 giây; thuộc tính time của testsuite trong JUnit là 178,933 giây, phản ánh hai đồng hồ đo ở hai phạm vi hơi khác nhau. Không cộng thời gian hoặc số test với lượt cũ.

Lượt này dùng Python 3.12.6, Windows 11, môi trường backend đã có sẵn; pip check không báo dependency hỏng. Đây không phải lượt cài sạch mới của ngày 05/12. Cảnh báo Starlette/TestClient về httpx không làm test lỗi.

Báo cáo dùng các hồ sơ TC/CMP01 trước đó với metadata gốc, không coi toàn bộ hồ sơ là một lượt chạy mới. Kiểm thử hiện có chưa xác nhận ba thành viên chạy độc lập trên ba máy hoặc đo hiệu năng/tải production. Bản báo cáo được soạn và kiểm tra trình bày sau khi suite này hoàn tất; thay đổi soạn thảo không sửa mã backend.

Bản rà soát theo yêu cầu văn phong và cân đối sản phẩm ngày 05/12 có 48 trang, 7 hình, 23 bảng và 22 nguồn tham khảo. report_validation.json là kết quả hiện hành, gồm đối chiếu sự kiện và bốn cấu hình với hồ sơ gốc, kiểm tra Word/PDF và SHA-256 của 48 ảnh đã xem. Xem [nội dung rà soát](../../docs/RA_SOAT_BAO_CAO_TONG_20261205.md) và [hướng dẫn nộp trước 20h00 ngày 07/12/2026](../../docs/HUONG_DAN_NOP_BAO_CAO_TONG.md).
