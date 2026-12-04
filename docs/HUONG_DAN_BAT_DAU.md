# Bắt đầu theo phần việc hiện tại

> Phạm vi TV1 đến 08/12: [12 việc chủ trì, 9 review và phần chuẩn bị đóng gói/nộp](TV1_DEN_0812.md). Mười việc chủ trì đã xong; PACK01/SUB01 và hai review còn chờ đầu vào tương ứng.

Cập nhật 04/12/2026. Hạn hoàn thiện 08/12 theo thông báo TV1; TV1 tự nộp. [Đầu vào chờ bàn giao](BAN_GIAO_CHO_TV2_TV3.md). Đọc [README](../README.md), [API contract](API_CONTRACT.md), [phân công](PHAN_CONG_CONG_BANG.md) và [kế hoạch](../plan/IMPLEMENTATION_PLAN.md). Trạng thái theo nhiệm vụ và bằng chứng; không theo giờ làm hoặc số dòng code.

## Phần đã có thể dùng

Academic, LMS, Finance, Notification và Hub logger đã có code/test. P2P 3-app, Hub 3-app, P2P 4-app và Hub 4-app có bằng chứng HTTP thật sau PR #22. Runner/fixture đã start, stop, reset cụm tạm; DUP01 có ba test API trong tiến trình. Kết quả kiểm chứng xem [hồ sơ hiện hành 04/12](../evidence/tv1_ready_20261204/README.md).

## TV1

Mười việc chủ trì đến hết 06/12 đã Hoàn thành: ADM01, API01, CFG01, ACA01, P2P01, CLI01, E2EP, EXTP, FAILP, REP01. Chương 1–2, hình P2P và contribution đã chốt; không chờ CMP01 để chốt lại REP01.

Bảy review đã thực hiện: DOC01, LMS01, NOT01, E2E00, HUB01, EXTH và CMP01. Đến 08/12 còn review FINAL01/QA01 khi các chủ trì có sản phẩm tương ứng. PACK01/SUB01 và phần nghiệm thu chung tiếp tục theo đầu vào trong kế hoạch. Chi tiết: [TV1 đến 06/12](TV1_DEN_0612.md).

## TV2

Tiếp tục phần chưa hoàn thành theo kế hoạch: lỗi Hub và Finance/FAILH, ENV01, REP02 và QA01. Giữ baseline Hub đã đóng băng trước mở rộng. Các module đã hoàn thành tiếp tục dùng contract và cấu hình hiện hành; không phải làm lại LMS/Hub baseline.

## TV3

CMP01 đã review đạt. Tiếp tục GUIDE01, REP03 và FINAL01 theo kế hoạch; OPT01 chỉ làm khi phần cơ sở an toàn. Finance, Notification, logger, dữ liệu, runner/fixture và DUP01 đã có sản phẩm được kiểm chứng, không còn được coi là khung. Phần chưa hoàn thành giữ nguyên để chủ trì tiếp tục.

## Chạy và bàn giao

Lệnh cho bốn cấu hình đã có ở [ghép nối](HUONG_DAN_GHEP_NOI.md). Test phần mình, lưu bằng chứng mới vào thư mục mới và giữ nguyên các snapshot gốc. Không lấy số test tổng để xác nhận Hub 4-app hoặc toàn bộ M05 đã xong.

```powershell
./.venv/Scripts/python.exe -m pytest -q
python scripts/check_structure.py
python scripts/analyze_plan.py --as-of 2026-12-04
```

Sửa đúng module, cập nhật hướng dẫn liên quan và bàn giao cho reviewer. [GitFlow hiện hành](GITFLOW_TV1.md) dành cho người dùng tự commit/push. Các biên bản 01/12 giữ làm lịch sử trong repo và bằng chứng.
