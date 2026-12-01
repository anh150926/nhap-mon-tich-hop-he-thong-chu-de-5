# TC-06 — Finance dừng trong P2P bốn ứng dụng

TV1 / EXTP hoặc FAILP. **Đã chạy đạt kỹ thuật ngày 01/12/2026, chờ TV3 review và đầu vào theo kế hoạch.** Kết quả: 200/PARTIAL; LMS/Notification có bản ghi; Finance khôi phục vẫn không có hóa đơn, không tự gửi bù.

[Case thật](../../evidence/p2p_extension/20261201_tv1/TC-06/case.json), [request](../../evidence/p2p_extension/20261201_tv1/TC-06/request.json), [response](../../evidence/p2p_extension/20261201_tv1/TC-06/response.json), [before](../../evidence/p2p_extension/20261201_tv1/TC-06/before.json), [after](../../evidence/p2p_extension/20261201_tv1/TC-06/after.json), [log](../../evidence/p2p_extension/20261201_tv1/TC-06/logs.txt). [run.json](../../evidence/p2p_extension/20261201_tv1/run.json) ghi nguồn, hash, phiên bản và baseline trước; cleanup xác nhận tiến trình test đã thoát. Fixture chung E2E00 chưa được nghiệm thu.

Chạy lại bằng python tests/run_p2p_baseline.py --phase extension vào thư mục mới. Baseline trước giữ nguyên; không coi đây là xác nhận M03/M04 hoặc cài sạch M05.

## Lượt rà soát mới

[Kết quả mới](../../evidence/tv1_final_review/20261201/extension/TC-06/case.json) và [nguồn chạy](../../evidence/tv1_final_review/20261201/extension/run.json). Các kết quả trước ở trên giữ nguyên lịch sử. Bản mới đã xác minh nguồn không đổi trong lúc chạy và teardown hoàn tất; vẫn chờ reviewer.
