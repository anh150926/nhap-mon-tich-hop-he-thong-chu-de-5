# TV1/PACK01 — chuẩn bị đóng gói

Công cụ tools/package_submission.py là phần chuẩn bị độc lập. PACK01 chính thức còn chờ FINAL01/M05; không coi bản nháp đã nộp hoặc đã nghiệm thu cài sạch.

```powershell
./.venv/Scripts/python.exe tools/package_submission.py --draft --output outputs/chu_de_05_DRAFT.zip
```

Gói có code/config mẫu, dữ liệu giả lập, tài liệu/báo cáo hiện có và evidence, gồm integration_changes.patch; bỏ .git, venv, cache, node_modules, runtime, file .env thật và DB. Nguồn được chọn phải nằm trong repo; không ghi đè ZIP đã có. PACKAGING_MANIFEST.json ghi kind=draft, final_acceptance=false, SHA-256 từng file và các đầu vào còn thiếu. Công cụ đọc lại từng member để kiểm tra byte/hash; đây chưa phải chạy cài sạch bản giải nén.

Không có --draft: công cụ từ chối khi FINAL01/M05 chưa Hoàn thành hoặc thiếu report/BAO_CAO_CHU_DE_5.pdf. Ngay cả khi các điều kiện đó có, gói chỉ là submission_candidate và final_acceptance=false cho đến khi nhóm chạy lại bản giải nén và xác nhận bản nộp.

- [x] Có công cụ và 4 test: lọc dữ liệu riêng/cache/DB, chặn final khi thiếu đầu vào, không ghi đè gói cũ; lỗi ghi không để ZIP dở ở tên đích.
- [ ] Hoàn tất báo cáo cuối FINAL01 và cross-check M05.
- [ ] Giải nén vào thư mục mới, tạo venv mới và làm theo README; kiểm tra đủ bốn cấu hình và lỗi.
- [ ] Kiểm tra PDF/ảnh/link, sửa lỗi rồi tạo lại ZIP mới.
- [ ] Nhóm trưởng xác nhận hạn/kênh nộp và đúng bản đã nghiệm thu; SUB01 chỉ ghi sau khi nộp thật.

Bằng chứng chuẩn bị ZIP và trạng thái draft được lưu tại evidence/packaging_preparation/20261201_tv1.json sau khi chạy công cụ. Không tự gửi hoặc upload bài.

Gói mới được kiểm tra CRC/hash trước khi công bố; nhật ký của lần đóng gói phát sinh sau ZIP và được lưu riêng, không tự đưa hash của ZIP vào chính manifest ZIP. Gói cũ trước rà soát giữ làm lịch sử và có thể thiếu .patch; dùng bản mới được liên kết trong kết quả rà soát.
