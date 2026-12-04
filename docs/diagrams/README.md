# Sơ đồ kiến trúc

TV1 phụ trách P2P/REP01; TV2 phụ trách Hub/REP02; TV3 phụ trách sequence/REP03.

| Bộ tệp | Vai trò hiện tại |
|---|---|
| arch_p2p_3app_verified.mmd/.svg/.png | P2P baseline ba ứng dụng đã kiểm chứng; dùng trong chương 1 |
| arch_p2p_4app_verified.mmd/.svg/.png | P2P mở rộng Notification đã kiểm chứng; dùng trong chương 1 |
| arch_hub_3app_verified.mmd/.svg/.png | Hub baseline ba ứng dụng đã kiểm chứng (TC-02); dùng trong chương 3–4 |
| arch_hub_4app_verified.mmd/.svg/.png | Hub mở rộng Notification đã kiểm chứng (TC-04, TC-05, TC-07); dùng trong chương 3–4 |
| arch_p2p_3app.mmd/.svg/.png | Lịch sử thiết kế baseline trước khi Finance được bàn giao |
| arch_p2p_4app_design.mmd/.svg/.png | Lịch sử thiết kế Notification trước EXTP |
| arch_hub_and_spoke.md/.svg/.png | Nguồn Mermaid và hình Hub lịch sử của TV2 trước PR #22 (nét đứt giữ thiết kế cũ; đã thay thế bằng bộ `arch_hub_*_verified`) |

Hình verified đã đối chiếu client và các ca kiểm thử (`TC-01/03` cho P2P; `TC-02/04/05/07` cho Hub); các bộ lịch sử không thay trạng thái code hiện tại. Giữ nguồn cùng ảnh xuất để sửa và tái dựng khi cần. Số quan hệ trong demo P2P là 2 trước và 3 sau mở rộng; bên Hub là 3 (1 vào Hub + 2 đích) trước và 4 (1 vào Hub + 3 đích) sau mở rộng; không đếm response thành quan hệ mới.

`render_p2p.py` tạo các bộ P2P từ mô hình bằng Python/Pillow và Arial hoặc DejaVu Sans. Đây là công cụ dựng hình, không phải dependency backend. Chạy lại script có thể tái tạo cả hình lịch sử và hình verified; không tự lấy nhãn trên hình lịch sử làm kết quả nghiệm thu hiện tại.

Sơ đồ Hub cuối đã hoàn thiện theo REP02; phần sequence tiếp tục theo REP03 của TV3. Xem [TV1 đến 08/12](../TV1_DEN_0812.md) và [API contract](../API_CONTRACT.md).
