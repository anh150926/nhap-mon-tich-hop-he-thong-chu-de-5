# Baseline Hub-and-Spoke — ba ứng dụng

**Trạng thái:** Đạt kiểm tra kỹ thuật; chờ nhóm/reviewer nghiệm thu E2EH và M03. Đây là baseline Hub trước EXTH; Notification chưa nằm trong route của Hub.

## Phiên bản xác định

- Commit nguồn đầy đủ: `78716caf35fb051d31c4b8e4b597a8b1dd66d2eb` (`develop` sau merge 02/12/2026).
- Cấu hình: ARCH=HUB, ENABLE_NOTIFICATION=0, DEMO_PROFILE=hub_3app; timeout 2 giây/đích, 8 giây chờ Hub.
- [Snapshot mã nguồn](20261202_merged/source.zip), [manifest và SHA-256 từng tệp](20261202_merged/baseline.json). ZIP lấy trực tiếp từ commit này bằng git archive, không lấy trạng thái làm việc có chỉnh sửa.
- Lượt kiểm chứng sau merge: Python 3.12.6/Windows; [môi trường thực tế](../../merge_review_20261202/environment.json).
- Sáu ca HTTP thật Hub đạt trong suite 180 test; Newman Hub 12 request/12 assertion đạt. [JUnit](../../merge_review_20261202/full_suite.xml), [Newman JSON](../../merge_review_20261202/newman/hub_baseline.json), [scenario và teardown](../../merge_review_20261202/scenarios/hub_3app/).
- Quan hệ nghiệp vụ: Academic → Hub, Hub → LMS, Hub → Finance: **3**. Một đăng ký thành công có hai delivery log đích, hóa đơn/ghi danh khớp ID.

## Tái lập

Để tái lập đúng phiên bản, giải nén source.zip vào thư mục riêng hoặc checkout commit trên trong một worktree riêng; tạo venv/cài requirements rồi chạy:

```powershell
./.venv/Scripts/python.exe -m pytest tests/test_e2e_hub.py -v
./.venv/Scripts/python.exe scripts/run_scenarios.py --profile hub_3app
```

Các lệnh dùng dữ liệu/cổng tạm và tự dọn tiến trình. Chạy lại có chủ đích sẽ tạo một lượt mới; không ghi đè bằng chứng cũ. requirements là bản hiện có, chưa thay nghiệm thu cài sạch ENV01.

## Hồ sơ bàn giao trước merge

TC-02/, TC-09/, missing_price/ và persistence/ giữ nguyên request/response/log từ TV2. Tài liệu cũ chưa gắn được commit cụ thể và ghi môi trường khác lượt kiểm chứng sau merge; không hồi tố môi trường hoặc bịa phiên bản cho các JSON lịch sử. Manifest 20261202_merged là nguồn định danh của baseline đã xác minh hiện tại.
