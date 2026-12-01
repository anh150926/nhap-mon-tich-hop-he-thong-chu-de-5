# TC-09/P2P — dữ liệu sai và trùng

Chủ trì TV1/E2EP. **Đã đạt kiểm tra kỹ thuật ngày 01/12/2026, chờ TV3 review.** Kết quả: 422 cho sáu input sai + ba ca bổ sung; 409 trùng; không tăng dữ liệu ở ba ứng dụng.

Nguồn nền 506876d và snapshot thay đổi chưa commit được ghi trong [run.json](../../../evidence/baseline_3app/p2p/20261201_tv1/run.json). Môi trường/phiên bản/thời gian và SHA-256 có trong gói đó. Test dùng ba tiến trình thật, cổng/DB riêng, khởi tạo trên thư mục mới; teardown được kiểm tra.

Bằng chứng thật: [case.json](../../../evidence/baseline_3app/p2p/20261201_tv1/TC-09/p2p/case.json), [request](../../../evidence/baseline_3app/p2p/20261201_tv1/TC-09/p2p/request.json), [response](../../../evidence/baseline_3app/p2p/20261201_tv1/TC-09/p2p/response.json), [before](../../../evidence/baseline_3app/p2p/20261201_tv1/TC-09/p2p/before.json), [after](../../../evidence/baseline_3app/p2p/20261201_tv1/TC-09/p2p/after.json), [logs](../../../evidence/baseline_3app/p2p/20261201_tv1/TC-09/p2p/logs.txt).

Đây là kết quả gói TV1 chạy bằng công cụ hỗ trợ, không phải xác nhận review của TV3 hoặc mốc chung M03. RUN01/E2E00 còn chờ TV3 sửa/ghép. Chạy lại bằng python tests/run_p2p_baseline.py và lưu thư mục mới.

## Lượt rà soát mới

[Kết quả mới](../../../evidence/tv1_final_review/20261201/baseline/TC-09/p2p/case.json) và [nguồn chạy](../../../evidence/tv1_final_review/20261201/baseline/run.json). Các kết quả trước ở trên giữ nguyên lịch sử. Bản mới đã xác minh nguồn không đổi trong lúc chạy và teardown hoàn tất; vẫn chờ reviewer.
