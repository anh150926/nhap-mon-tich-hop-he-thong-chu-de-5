# TC-09 — dữ liệu sai và đăng ký trùng

E2EP/E2EH đã có kết quả đạt và chốt kỹ thuật; xem từng nhánh để đọc đúng nguồn, thời điểm và cấu hình:

- [P2P](p2p/case.md): input sai trả 422, đăng ký trùng trả 409; không phát lại sự kiện hoặc tăng dữ liệu đích.
- [Hub](hub/case.md): cùng quy tắc tại Academic và validation canonical tại Hub; không phát sinh dữ liệu đích khi đầu vào sai.

Các bộ request/response/before/after/log gốc được liên kết tại hai trang trên. [Ma trận test](../../docs/TEST_MATRIX.md) và [quyết định chốt](../../docs/CHOT_KY_THUAT_TV1.md) là trạng thái hiện hành. Kết quả baseline không thay kiểm thử Hub 4-app chưa có.
