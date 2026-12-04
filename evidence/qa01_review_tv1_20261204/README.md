# Bằng chứng review kỹ thuật QA01 từ TV1 ngày 04/12/2026

Review theo yêu cầu TV1, source `3d344ef`, Python 3.12.6/Windows. Dùng lại venv đã cài từ lượt tích hợp Git; lượt này không tạo venv mới. Xem [biên bản](../../docs/REVIEW_QA01_TV1_20261204.md).

- [run.json](run.json): phạm vi, thời điểm, commit, môi trường, lệnh, mã thoát và kết quả đối chiếu hash.
- [pip_check.txt](pip_check.txt): kiểm dependency đạt.
- [focused_tests.txt](focused_tests.txt), [JUnit](focused_tests.xml): 6 test đạt, 0 failed/error/skipped trong 50,35 giây. Ba ca DUP01 dùng TestClient; hai ca Hub4 và một ca P2P4 Finance-down dùng cụm/HTTP thật. Một cảnh báo deprecation Starlette/TestClient.
- [Smoke P2P3](smoke_p2p_3app.txt), [Hub3](smoke_hub_3app.txt), [P2P4](smoke_p2p_4app.txt), [Hub4](smoke_hub_4app.txt): mỗi profile 1 test đạt. Thư mục `smoke/` giữ request/response, log runner và cleanup.json của chính lượt này.

Bốn cleanup.json đều xác nhận cổng đã đóng, DB tạm và runner record đã dọn. 78 hash source khớp lượt tích hợp đã đạt 282 test; 18 tệp evidence TC-05/06/07/08 giữ nguyên hash trước/sau. Các số 6 test tập trung và 4 smoke không được cộng vào số liệu lịch sử hoặc biến thành kết quả ba thành viên tự chạy.

Không chạy lại toàn bộ suite và không thay nghiệm thu cá nhân/nhóm M05/M06. Tài liệu QA01 được review về nội dung và hành vi phần mềm; chưa chứng minh các thành viên đã tự trình bày bảo vệ.
