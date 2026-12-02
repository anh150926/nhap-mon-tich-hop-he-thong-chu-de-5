# Postman — chạy đúng folder và profile

TV1 sở hữu collection P2P; TV2 sở hữu Hub; TV3 cung cấp environment. Environment chỉ cấu hình client, không start/reset server.

| Folder P2P | Profile/điều kiện | Dữ liệu mặc định | Request/assertion |
|---|---|---|---:|
| P2P baseline 3 app — TC-01 + TC-09 | p2p_3app; ba DB đầu vào mới/rỗng | SV001/THHT01/2026-1 | 20/20 |
| EXTP — TC-03 P2P bốn ứng dụng | p2p_4app; cả bốn app khỏe | SV002/THHT02/2026-1 | 10/10 |
| FAILP — TC-06 Finance dừng | p2p_4app; dừng đúng Finance trước folder | SV004/THHT01/2026-1 | 8/8 |
| Academic smoke — không thay baseline E2EP | Smoke giai đoạn đầu, giữ lịch sử | SV005/THHT02/2026-2 | 7 request |

Chọn đúng một folder, không dùng Run toàn collection để thay các bước start/stop giữa profile. Academic health kiểm tra ARCH=P2P trước khi gửi nghiệp vụ. Chạy lại cùng SV/môn/kỳ sẽ 409: dùng cụm tạm mới do script tạo hoặc sửa dữ liệu/assertion nhất quán; không reset DB đang dùng để chữa test.

```powershell
newman run postman/p2p.postman_collection.json -e postman/environments/p2p_3app.postman_environment.json --folder "P2P baseline 3 app — TC-01 + TC-09"
./.venv/Scripts/python.exe tests/run_p2p_baseline.py --phase extension
```

Script tạo cụm P2P riêng; chạy EXTP khi Finance khỏe, dừng Finance trước FAILP, khôi phục và GET đối soát không tự tạo hóa đơn thiếu; cuối cùng dọn các tiến trình test. Windows npm shim được chuyển sang JS; có thể truyền --newman-cli path/newman.js --node path/node.exe. Không có Newman thì ghi not_run, không coi là Postman đạt.

[Kết quả baseline mới](../evidence/tv1_final_review/20261201/baseline/run.json) và [mở rộng mới](../evidence/tv1_final_review/20261201/extension/run.json) giữ exported JSON/TXT, snapshot và hash. Biến p2p_*, extp_* và failp_* tách khỏi event_id trống của environment. TC-09 kiểm tra input sai/trùng tại Academic; không thay DUP01 nhận lặp ở đích. Hub E2EH đã có baseline từ TV2; EXTH/FAILH còn chờ. Collection Hub mới cần profile hub_3app sạch, folder `Baseline Hub 3-app (TC-02 & TC-09/hub)`; xem kết quả lượt ghép tại evidence/merge_review_20261202/. Không chạy collection baseline trên DB đã có đăng ký mẫu.
