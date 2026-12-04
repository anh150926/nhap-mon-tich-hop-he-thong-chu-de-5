# Cấu trúc dự án và bản đồ trách nhiệm

Cập nhật 04/12/2026. [README](../README.md), [kế hoạch](../plan/IMPLEMENTATION_PLAN.md) và [TV1 đến 08/12](TV1_DEN_0812.md) là nơi đọc trạng thái hiện hành. Các hồ sơ có ngày 01–03/12 là lịch sử theo thời điểm ghi nhận, không thay danh sách việc còn chờ hiện tại.

```text
common/       Config, HTTP client, JSON logger và helper profile — TV1
data/         Seed/test_cases — TV3; examples theo contract — TV1
services/     Academic — TV1; LMS — TV2; Finance/Notification — TV3
hub/          API/router/mapper/routes — TV2; logger SQLite — TV3
scripts/      Runner/reset/scenarios, đối soát và phân tích kế hoạch
tests/        Unit/API/E2E, fixture chung và controller regressions
postman/      Collection P2P/Hub và bốn environment
plan/         Kế hoạch Excel/CSV/Markdown; báo cáo phụ thuộc/tiến độ
docs/         Contract, hướng dẫn, phân công, test, lịch sử và diagrams
report/       Chương riêng, contributions, đề cương và bản tổng đang ghép
evidence/     Request/response, log, snapshot/hash và kết quả theo TC/lượt chạy
tools/        Thu bằng chứng TV1, tạo gói và kiểm tra ZIP/venv mới
runtime/      README; DB/log sinh khi chạy và không đưa vào Git
```

## Thành phần đã dùng được

Academic/common/client, LMS, Finance, Notification và Hub/logger có code/test. P2P 3-app, Hub 3-app, P2P 4-app và Hub 4-app có kiểm chứng HTTP thật. Hub4/EXTH được ghép qua PR #22. Runner/fixture start/stop/reset cụm tạm và kiểm tra teardown; DUP01 kiểm tra API đích trong tiến trình.

`analyze_plan.py` tổng hợp phụ thuộc, trạng thái và ngày mục tiêu từ CSV, không yêu cầu giờ làm. `check_structure.py` chỉ kiểm tra file/cú pháp; hai công cụ này không thay bằng chứng nghiệp vụ.

## Phần chưa hoàn thiện

EXTH/CMP01 đã chốt kỹ thuật. FAILH và các sản phẩm ENV01/GUIDE01/REP02/REP03/FINAL01/QA01 còn lại tiếp tục theo người phụ trách. Không xóa file khung của các nhiệm vụ này. M04/M05 và các mốc sau chưa tự chuyển Hoàn thành.

Chương 1–2 và contribution P2P của TV1 đã chốt; báo cáo tổng/PDF cuối chưa hoàn thành. Sơ đồ nguồn và ảnh xuất giữ cùng nhau; [hướng dẫn diagrams](diagrams/README.md) phân biệt hình verified với thiết kế lịch sử.

## Bản đồ sửa tệp

| Thành viên | Nơi phụ trách chính |
|---|---|
| TV1 | API_CONTRACT, data/examples, common, services/academic, test/client/P2P, chương 1–2 và contribution P2P |
| TV2 | services/lms, hub API/router/mapper/routes, test/Postman Hub, chương 3–4, môi trường và bảo vệ |
| TV3 | services/finance, services/notification, hub/logger, seed, runner/fixture/đối soát, chương 5–6 và ghép báo cáo |

Danh mục tệp chính theo chủ trì/mã việc: [PROJECT_STRUCTURE.json](PROJECT_STRUCTURE.json). Không liệt kê toàn bộ file sinh trong mỗi lượt evidence. Khi đổi đường dẫn chính, cập nhật danh mục và các liên kết; giữ nguyên hash/snapshot gốc.

## Bốn cấu hình

| Profile | ARCH | ENABLE_NOTIFICATION | Trạng thái |
|---|---|---|---|
| p2p_3app | P2P | 0 | Đã kiểm chứng |
| hub_3app | HUB | 0 | Đã kiểm chứng |
| p2p_4app | P2P | 1 | Đã kiểm chứng |
| hub_4app | HUB | 1 | Chờ EXTH |

Runner/helper profile đặt runtime và DB riêng. `.env.example` là cấu hình mẫu, không tự nạp `.env`. [Bắt đầu theo thành viên](HUONG_DAN_BAT_DAU.md), [ghép nối](HUONG_DAN_GHEP_NOI.md), [GitFlow hiện hành](GITFLOW_TV1.md).

Phần chuẩn bị PACK01/SUB01 đến 08/12 dùng tools/verify_package.py và [checklist TV1](TV1_DEN_0812.md); các nhiệm vụ TV2/TV3 chưa hoàn thành tiếp tục giữ nguyên.
