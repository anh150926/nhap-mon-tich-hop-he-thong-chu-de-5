# TC-04 — Mở rộng Hub lên 4 ứng dụng (thêm Notification)

Chủ trì: TV2. Mã việc: EXTH. Cấu hình: `ARCH=HUB`, `ENABLE_NOTIFICATION=1` (`hub_4app`).

**Trạng thái: Đạt kỹ thuật (chờ TV3 review).**

- Phiên bản/commit nền: `78716ca` (nhánh `feat/tv2-exth-notification`)
- Môi trường: Windows 11, Python 3.15.0
- Thời điểm chạy: `2026-12-03T12:30:43+07:00`
- Input: `TC-VALID-02` (`SV002`, `THHT02`, `2026-1`)
- `event_id`: `af4a5618-3626-4f88-8042-82565cf42aa5`
- `registration_id`: `8e70e02f-9301-4d30-a805-85b03f77c1ce`
- Kết quả thực tế: Academic trả `201`, `integration_status = SUCCESS`, Hub định tuyến đủ 3 đích (`lms`, `finance`, `notification` đều `201/SUCCESS`), `GET /logs` ghi nhận 3 bản ghi, `GET /notifications` có 1 bản ghi `SIMULATED`, không sửa code nghiệp vụ của Academic/LMS/Finance.
- Bằng chứng đính kèm: `before.json`, `request.json`, `response.json`, `after.json`, `logs.txt`, `diff_hub.txt`.


## Review kỹ thuật sau ghép 03/12

TV1 là reviewer EXTH theo kế hoạch hiện hành. PR #22 đã merge; ca Hub4 chạy lại trong venv mới, ba đích và log được đối soát. Ghi chú chờ TV3 phía trên thuộc hồ sơ gốc của TV2 trước review; không đổi ID/thời điểm hay các JSON nguồn. [Rà soát sau ghép](../deep_sync_20261203/unpacked/verification.json).
