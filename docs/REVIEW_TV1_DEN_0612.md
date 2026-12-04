# Review kỹ thuật do TV1 phụ trách đến 06/12

> Hồ sơ lịch sử theo ngày ghi trong tài liệu. Trạng thái hiện hành ngày 04/12: EXTH và CMP01 đã review đạt; TV1 xong 10/12 việc chủ trì và 7/9 review. Xem [TV1 đến 08/12](TV1_DEN_0812.md) và [đầu vào còn chờ](BAN_GIAO_CHO_TV2_TV3.md); không dùng ghi chú chờ cũ bên dưới làm trạng thái hiện tại.

> Cập nhật đồng bộ 03/12: [PR #22](https://github.com/anh150926/nhap-mon-tich-hop-he-thong-chu-de-5/pull/22) đã đưa EXTH/Notification qua Hub vào develop. TV1 review kỹ thuật đạt: 184 test trên nhánh, smoke Hub4 1/1 và 232 test trên bản ghép với phần TV1. Các đoạn có ngày/lượt chạy trước bên dưới được giữ làm lịch sử; EXTH không còn là đầu vào thiếu. CMP01, FAILH, báo cáo cuối và kiểm tra toàn nhóm vẫn cần hoàn thiện. [Bằng chứng](../evidence/github_sync_20261203/run.json).

> Rà soát bổ sung mới nhất: **193 test và sáu ca HTTP thật đạt**, gồm 13 regression controller; xem [RA_SOAT_BO_SUNG_TV1_20261202.md](RA_SOAT_BO_SUNG_TV1_20261202.md). Số 180 trong các phần mô tả lượt trước giữ làm lịch sử.

> Cập nhật ưu tiên ngày 02/12 theo chỉ đạo người dùng: chốt kỹ thuật bằng sản phẩm/test/bằng chứng, không dùng Form/chữ ký hình thức làm cổng chặn. [CHOT_KY_THUAT_TV1.md](CHOT_KY_THUAT_TV1.md) thay các yêu cầu xin xác nhận trước đây; owner/reviewer giữ để phân công, không ghi người khác đã ký.

Thực hiện ngày 02/12/2026 bằng agent theo yêu cầu TV1; không giả chữ ký thành viên. [Kết quả máy đọc](../evidence/tv1_until_0612_20261202/review.json), [suite venv mới](../evidence/tv1_until_0612_20261202/clean_run/full_suite.xml).

| Việc | Chủ trì | Kết quả review | Nội dung kiểm tra / đầu vào còn thiếu |
|---|---|---|---|
| DOC01 | TV3 | technical_review_passed | Ma trận/đề cương/Postman khớp yêu cầu; sửa nhầm reviewer TC-08 từ TV1 thành TV2 theo kế hoạch. |
| LMS01 | TV2 | technical_review_passed | Test validation/ID/idempotency/đồng thời đạt; P2P và Hub tạo enrollment thật. |
| NOT01 | TV3 | technical_review_passed | Mock/persistence/strict payload/registration conflict và đồng thời đạt; P2P4 và Finance-down ghi Notification thật. |
| E2E00 | TV3 | technical_review_passed | Runner smoke qua port/DB tạm, dọn và reset; fixture không tự chạy khi collection. |
| HUB01 | TV2 | technical_review_passed | Canonical/ACK/validation/log đạt; LMS đích đầu lỗi vẫn tạo hóa đơn Finance; Hub dừng trả 503, đích còn health. |
| EXTH | TV2 | awaiting_owner_delivery | routes.json chỉ có LMS/Finance; chưa có mapper/ACK/TC-04 cho Notification. Cần baseline diff giữ app cũ, route/mapper/ACK và bằng chứng Hub4. |
| CMP01 | TV3 | awaiting_owner_delivery | compare_results.py còn NotImplementedError; connection_counts.md còn khung; chưa đối soát đủ Hub4. TV1 đã cung cấp JSON đối chiếu hai baseline. |

Năm mục review có sản phẩm đã kiểm tra; EXTH/CMP01 chưa có đầu vào hoàn chỉnh để nghiệm thu. Đây là kết quả có bằng chứng, không đánh dấu hai mục chưa triển khai thành đạt. Người chủ trì nhận finding và bàn giao lại; TV1 kiểm tra các ca bị ảnh hưởng sau thay đổi. Review DOC01 đã sửa nhầm reviewer TC-08 trong bảng tổng hợp, kế hoạch vẫn giữ nguyên TV2.

Hub dừng/LMS dừng ở lượt mới là baseline Hub ba app; không dùng thay FAILH/TC-05/07 bốn app. Việc TV1 review EXTH/CMP01 không chuyển quyền chủ trì code sang TV1.
