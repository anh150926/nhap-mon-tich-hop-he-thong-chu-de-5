# Cấu trúc dự án và bản đồ trách nhiệm

> Ghi chép giai đoạn trước. Bản ghép/sửa lỗi ngày 02/12 tại [MERGE_REVIEW_20261202.md](MERGE_REVIEW_20261202.md) cập nhật Finance, runner, E2E00, Hub baseline và DUP01; không coi các finding/trạng thái cũ bên dưới là kết quả hiện tại.

Cây dưới là bản đồ cấu trúc ban đầu, không gồm .git, cache và .gitkeep. Các service đã có code/test; TV1 bổ sung tests/p2p_support.py, tests/run_p2p_baseline.py và baseline P2P thật tại evidence/baseline_3app/p2p/20261201_tv1. Danh mục máy đọc cập nhật trong PROJECT_STRUCTURE.json; tiến độ và phần còn thiếu xem BAN_GIAO_TV1_20261201.md/REVIEW_TV1_MOC_0312.md. Tệp tồn tại không tự thay nghiệm thu.

## Cây thư mục hiện có

```text
Bài tập lơn nhập môn tích hợp hệ thống/
├── common/
│   ├── __init__.py
│   ├── config.py
│   ├── http_client.py
│   ├── logger.py
│   └── README.md
├── data/
│   ├── examples/
│   │   ├── academic_event.json
│   │   └── registration_request.json
│   ├── README.md
│   ├── seed_data.json
│   └── test_cases.json
├── docs/
│   ├── diagrams/
│   │   └── README.md
│   ├── API_CONTRACT.md
│   ├── CAU_TRUC_DU_AN.md
│   ├── DIEU_PHOI_CONG_VIEC.md
│   ├── HUONG_DAN_BAT_DAU.md
│   ├── P2P_VS_HUB_CHANGE_DIFF.md
│   ├── PHAN_CONG_CONG_BANG.md
│   ├── PHAN_TICH_YEU_CAU_CHU_DE_5.md
│   ├── PROJECT_STRUCTURE.json
│   ├── QA_BAO_VE.md
│   └── TEST_MATRIX.md
├── evidence/
│   ├── baseline_3app/
│   │   ├── hub/
│   │   │   └── README.md
│   │   └── p2p/
│   │       └── README.md
│   ├── final_run/
│   │   └── README.md
│   ├── optional_latency/
│   │   └── README.md
│   ├── TC-01/
│   │   └── case.md
│   ├── TC-02/
│   │   └── case.md
│   ├── TC-03/
│   │   └── case.md
│   ├── TC-04/
│   │   └── case.md
│   ├── TC-05/
│   │   └── case.md
│   ├── TC-06/
│   │   └── case.md
│   ├── TC-07/
│   │   └── case.md
│   ├── TC-08/
│   │   └── case.md
│   ├── TC-09/
│   │   ├── hub/
│   │   │   └── case.md
│   │   ├── p2p/
│   │   │   └── case.md
│   │   └── case.md
│   ├── TC-10/
│   │   ├── TV1/
│   │   │   └── case.md
│   │   ├── TV2/
│   │   │   └── case.md
│   │   ├── TV3/
│   │   │   └── case.md
│   │   └── case.md
│   ├── templates/
│   │   └── case.template.md
│   └── README.md
├── hub/
│   ├── __init__.py
│   ├── app.py
│   ├── logger.py
│   ├── README.md
│   ├── router.py
│   ├── routes.json
│   └── transformers.py
├── plan/
│   ├── IMPLEMENTATION_PLAN.csv
│   ├── IMPLEMENTATION_PLAN.md
│   ├── IMPLEMENTATION_PLAN.xlsx
│   ├── SCHEDULE_ANALYSIS.json
│   └── SCHEDULE_ANALYSIS.md
├── postman/
│   ├── environments/
│   │   ├── hub_3app.postman_environment.json
│   │   ├── hub_4app.postman_environment.json
│   │   ├── p2p_3app.postman_environment.json
│   │   └── p2p_4app.postman_environment.json
│   ├── hub.postman_collection.json
│   ├── p2p.postman_collection.json
│   └── README.md
├── report/
│   ├── chapters/
│   │   ├── 01_bai_toan.md
│   │   ├── 02_co_so_ly_thuyet.md
│   │   ├── 03_thiet_ke_chung.md
│   │   ├── 04_trien_khai_hai_kien_truc.md
│   │   ├── 05_kiem_thu_so_sanh.md
│   │   └── 06_ket_luan.md
│   ├── contributions/
│   │   └── p2p_implementation.md
│   ├── BAO_CAO_CHU_DE_5.md
│   ├── connection_counts.md
│   ├── DE_CUONG_BAO_CAO.md
│   └── README.md
├── runtime/
│   └── README.md
├── scripts/
│   ├── analyze_plan.py
│   ├── benchmark_compare.py
│   ├── check_structure.py
│   ├── compare_results.py
│   ├── README.md
│   ├── reset_demo.py
│   ├── run_cluster.py
│   └── run_scenarios.py
├── services/
│   ├── academic/
│   │   ├── __init__.py
│   │   ├── app.py
│   │   ├── hub_client.py
│   │   ├── p2p_client.py
│   │   ├── README.md
│   │   ├── repository.py
│   │   └── schemas.py
│   ├── finance/
│   │   ├── __init__.py
│   │   ├── app.py
│   │   ├── billing.py
│   │   ├── README.md
│   │   ├── repository.py
│   │   └── schemas.py
│   ├── lms/
│   │   ├── __init__.py
│   │   ├── app.py
│   │   ├── README.md
│   │   ├── repository.py
│   │   └── schemas.py
│   ├── notification/
│   │   ├── __init__.py
│   │   ├── app.py
│   │   ├── README.md
│   │   ├── repository.py
│   │   └── schemas.py
│   └── __init__.py
├── tests/
│   ├── conftest.py
│   ├── README.md
│   ├── test_academic.py
│   ├── test_e2e_hub.py
│   ├── test_e2e_p2p.py
│   ├── test_finance.py
│   ├── test_hub_logger.py
│   ├── test_idempotency.py
│   ├── test_lms.py
│   ├── test_notification.py
│   ├── test_plan_schedule.py
│   └── test_transformers.py
├── .env.example
├── .gitignore
├── README.md
└── requirements.txt
```

## Điểm vào theo thành viên

| Thành viên | Nơi sửa chính | Phần test/tài liệu |
|---|---|---|
| TV1 | docs/API_CONTRACT.md, data/examples/, common/, services/academic/ | test_academic, test_e2e_p2p, Postman P2P, chương 1–2, phần P2P gửi chương 4 |
| TV2 | services/lms/, hub/app.py, router.py, transformers.py, routes.json | test_lms, test_transformers, test_e2e_hub, Postman Hub, chương 3–4; review ACA01/CLI01/REP03 |
| TV3 | services/finance/, services/notification/, hub/logger.py, scripts/ và fixture | test_finance/notification/hub_logger/idempotency, seed, README, chương 5–6, báo cáo tổng |

Reviewer và ưu tiên theo Implementation Plan. Mỗi tệp có chủ trì; hỗ trợ qua phần việc được bàn giao rõ. Hướng dẫn từng bước: [HUONG_DAN_BAT_DAU.md](HUONG_DAN_BAT_DAU.md).

## Phân biệt trạng thái tệp

- **Đã dùng được:** analyze_plan.py và 7 test mô hình lịch từ lần trước; check_structure.py chỉ kiểm tra tệp/cú pháp. Đây không phải demo nghiệp vụ.
- **Backend đã cài một phần:** Academic/config/client baseline của TV1 và LMS/Hub/mapper của TV2 đã có test. Finance/Notification/logger bền vững và script demo chung còn khung. Xem BAN_GIAO_TV1_20261201.md; chưa nghiệm thu đủ luồng ba app.
- **Dữ liệu/công cụ:** TV3 đã điền seed/test_cases, cập nhật Postman/ma trận/đề cương. Examples là JSON giả lập; chỉ xác nhận ca Postman đạt sau khi chạy thật.
- **Evidence/báo cáo:** case.md đều Chưa chạy; chapter/bảng/tệp tổng là khung. Chỉ thêm kết quả/log/ảnh/PDF sau khi triển khai thật.
- **Runtime:** chỉ README được giữ trong Git; DB/log và bốn thư mục profile sẽ sinh lúc chạy. Không đặt DB chung cho các service hoặc trộn bốn cấu hình.

## Bốn cấu hình và dữ liệu sinh

| Profile | ARCH | ENABLE_NOTIFICATION | Thư mục dữ liệu khi chạy |
|---|---|---:|---|
| p2p_3app | P2P | 0 | runtime/p2p_3app/ |
| p2p_4app | P2P | 1 | runtime/p2p_4app/ |
| hub_3app | HUB | 0 | runtime/hub_3app/ |
| hub_4app | HUB | 1 | runtime/hub_4app/ |

Profile chỉ là tên ngắn; TV1/TV3 chốt loader ở CFG01/RUN01. .env.example chưa tự nạp. Trong Hub, cờ Notification chỉ điều khiển Hub. routes.json hiện chỉ có LMS/Finance; mapper/client chưa có adapter Notification để giữ bước thay đổi sau baseline.

## Liên hệ kế hoạch và bàn giao

Các đường dẫn chính giữ nguyên theo kế hoạch, không chuyển các test gốc sang thư mục khác. Tệp mới giúp phân chia nội bộ, không tạo thêm đầu việc/giờ mặc định. Schemas riêng từng app; common chỉ chứa hạ tầng. Finance sở hữu billing. TV3 logger/TV2 Hub API dùng interface trong API_CONTRACT.

Lưu baseline thật ở evidence/baseline_3app/p2p hoặc hub trước EXTP/EXTH. Bằng chứng TC-09 chia theo nhánh, TC-10 theo thành viên. Báo cáo chia chapter, TV1 gửi contributions/p2p_implementation.md cho TV2, TV3 ghép bản tổng.

Danh mục máy đọc được: PROJECT_STRUCTURE.json. Khi thêm/đổi đường dẫn, cập nhật danh mục và tài liệu liên quan; không sửa kế hoạch/contract ngầm. Không tạo commit/push trong lần dựng khung này.
