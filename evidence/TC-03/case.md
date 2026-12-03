# TC-03 — mở rộng P2P bốn ứng dụng

TV1 / EXTP. **Đạt kiểm tra kỹ thuật 01/12; EXTP đã chốt ngày 02/12 theo [quyết định](../../docs/CHOT_KY_THUAT_TV1.md).** Kết quả: 201/SUCCESS; thông báo SIMULATED đúng người nhận và hai ID; ba quan hệ.

[Case thật](../../evidence/p2p_extension/20261201_tv1/TC-03/case.json), [request](../../evidence/p2p_extension/20261201_tv1/TC-03/request.json), [response](../../evidence/p2p_extension/20261201_tv1/TC-03/response.json), [before](../../evidence/p2p_extension/20261201_tv1/TC-03/before.json), [after](../../evidence/p2p_extension/20261201_tv1/TC-03/after.json), [log](../../evidence/p2p_extension/20261201_tv1/TC-03/logs.txt). [run.json](../../evidence/p2p_extension/20261201_tv1/run.json) ghi nguồn, hash, phiên bản và baseline trước; cleanup xác nhận tiến trình test đã thoát. Fixture chung E2E00 đã được ghép và chốt kỹ thuật; Hub 4-app/M05 toàn nhóm vẫn chờ phần còn thiếu.

Chạy lại bằng python tests/run_p2p_baseline.py --phase extension vào thư mục mới. Baseline trước giữ nguyên; M03 đã chốt riêng; lượt này không thay nghiệm thu toàn bộ M04/M05.

## Lượt rà soát mới

[Kết quả mới](../../evidence/tv1_final_review/20261201/extension/TC-03/case.json) và [nguồn chạy](../../evidence/tv1_final_review/20261201/extension/run.json). Các kết quả trước ở trên giữ nguyên lịch sử. Bản mới đã xác minh nguồn không đổi trong lúc chạy và teardown hoàn tất; kết quả đã được chốt kỹ thuật trong hồ sơ hiện hành.
