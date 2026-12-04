# Review kỹ thuật TV1 — chuẩn bị mốc 03/12/2026

> Hồ sơ lịch sử theo ngày ghi trong tài liệu. Trạng thái hiện hành ngày 04/12: EXTH và CMP01 đã review đạt; TV1 xong 10/12 việc chủ trì và 7/9 review. Xem [TV1 đến 08/12](TV1_DEN_0812.md) và [đầu vào còn chờ](BAN_GIAO_CHO_TV2_TV3.md); không dùng ghi chú chờ cũ bên dưới làm trạng thái hiện tại.

> **Hồ sơ lịch sử 01/12.** Trạng thái hiện hành ở [hướng dẫn hiện tại](HUONG_DAN_BAT_DAU.md) và [quyết định chốt](CHOT_KY_THUAT_TV1.md). Finding, số test, nhánh và yêu cầu review cũ bên dưới chỉ mô tả thời điểm ghi nhận; không dùng lại làm việc đang chờ. Các nhiệm vụ chưa hoàn thành tiếp tục theo kế hoạch.

> Ghi chép giai đoạn trước. Bản ghép/sửa lỗi ngày 02/12 tại [MERGE_REVIEW_20261202.md](MERGE_REVIEW_20261202.md) cập nhật Finance, runner, E2E00, Hub baseline và DUP01; không coi các finding/trạng thái cũ bên dưới là kết quả hiện tại.

Rà soát nguồn nền develop `506876d`, cập nhật 01/12/2026. Đây là review bằng source/test/evidence; nhóm trưởng và reviewer từng việc xác nhận trước khi chuyển Hoàn thành. Giờ/phân công không thay đổi.

| Việc TV1 review | Kết quả kiểm tra | Phần còn chờ |
|---|---|---|
| LMS01 | Test 32 lời gọi đồng thời, conflict/validation đạt; P2P HTTP thật tạo đúng ghi danh | TV2 xác nhận bàn giao; không còn bốn finding cũ |
| HUB01 | Test API/router/ACK đạt; strict credits/recipient và route baseline đã sửa | E2EH/TC-02 chính thức và baseline Hub do TV2 bàn giao |
| NOT01 | Test API mock, nhận lặp/conflict, lọc ID và dữ liệu qua restart đạt | Chưa nối vào P2P/Hub trước EXTP/EXTH; chỉ chốt service độc lập |
| E2E00 | Đã có fixture ban đầu nhưng chưa đạt tiêu chí dừng/dọn/reset | TV3 sửa RUN01/E2E00; test P2P hiện chạy riêng |
| DOC01 | Có ma trận, seed và đề cương | Đề cương vẫn gọi Notification tùy chọn; timeout nói 3–4 đích thay vì tối đa 3; cần chủ tài liệu sửa và review |

## Các việc cần TV3 xử lý

1. RUN01: `stop` báo thành công/xóa metadata nhưng tiến trình vẫn nghe cổng trên Windows. Cần đợi dừng thực sự và giữ bản ghi nếu dừng thất bại, chỉ tác động tiến trình đã tạo.
2. Reset: `with sqlite3.connect(...)` chưa đóng handle trước unlink, đã tái hiện WinError 32. Đóng connection rõ ràng trước xóa và chỉ reset profile đã dừng.
3. Runner khi capture output trong đường dẫn có dấu có thể UnicodeEncodeError sau khi service đã start; thống nhất UTF-8 và dọn cả đường startup lỗi.
4. E2E00: fixture cần DB/cổng riêng và reset/teardown dùng được; run_scenarios.py vẫn là khung. Có thể nhận assertion P2P tại tests/test_e2e_p2p.py, không dùng harness TV1 thay nghiệm thu công cụ chung.
5. FIN01/DUP01: gửi lại đúng event sau khi bỏ đơn giá hiện tại vẫn trả 422 PRICE_NOT_FOUND thay vì hóa đơn cũ. Tra bản ghi lặp/conflict trước khi cần đơn giá mới và kiểm tra nguyên tử.
6. DOC01: sửa các mô tả nêu trên; cập nhật tài liệu đã cũ theo sản phẩm thật. Dữ liệu kỳ ngoài catalog và kỳ hợp lệ thiếu giá là hai ca khác nhau.

Source hai bạn được giữ nguyên. Kết quả audit tái hiện trong [review.json](../evidence/review_tv1_20261201/review.json); dữ liệu audit là kiểm tra đặc tính, không thay baseline nghiệp vụ. Bốn finding Hub/LMS cũ đã đóng trên source hash hiện tại; giữ nguyên báo cáo lịch sử trong evidence/integration_review_20261201.

## Phần cần nhóm xác nhận

- TV3 review API01; TV2 review CFG01/ACA01/CLI01/P2P01; TV3 review E2EP.
- Xác nhận ADM01, phạm vi/hạn giảng viên và M01; review ứng dụng độc lập M02.
- M03 chỉ chốt khi đủ P2P + Hub baseline, review và các đầu vào. Hiện P2P có [bằng chứng kỹ thuật](../evidence/baseline_3app/p2p/20261201_tv1/run.json), không suy ra cả nhóm đã đạt M03.
