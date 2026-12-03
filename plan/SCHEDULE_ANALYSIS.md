# Phân tích phụ thuộc và tiến độ

Ngày rà soát: 2026-12-03. Nguồn: IMPLEMENTATION_PLAN.csv.

Theo dõi theo nhiệm vụ, người phụ trách, sản phẩm và ngày mục tiêu. Điều kiện đủ đầu vào không thay cho việc thực hiện, kiểm thử và review của chính đầu việc.

| Thành viên | Việc cá nhân cơ sở | Đã hoàn thành | Quá hạn |
| --- | --- | --- | --- |
| TV1 | 12 | 10 | 0 |
| TV2 | 9 | 5 | 0 |
| TV3 | 12 | 8 | 0 |

Tổng 40 việc; 26 Hoàn thành, gồm cả việc cá nhân và mốc chung.

| Mã | Chủ trì | Review | Ưu tiên | Trạng thái | BĐ mục tiêu | HT mục tiêu | Chờ bắt đầu | Chờ nghiệm thu |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ADM01 | TV1 | TV2 | P0 | Hoàn thành | 2026-11-28 | 2026-11-28 | — | — |
| M01 | ALL | ALL | P0 | Hoàn thành | 2026-11-29 | 2026-11-29 | — | — |
| API01 | TV1 | TV3 | P0 | Hoàn thành | 2026-11-29 | 2026-11-29 | — | — |
| CFG01 | TV1 | TV2 | P0 | Hoàn thành | 2026-11-29 | 2026-11-29 | — | — |
| DAT01 | TV3 | TV2 | P0 | Hoàn thành | 2026-11-29 | 2026-11-30 | — | — |
| DOC01 | TV3 | TV1 | P1 | Hoàn thành | 2026-11-29 | 2026-11-30 | — | — |
| ACA01 | TV1 | TV2 | P0 | Hoàn thành | 2026-11-30 | 2026-12-01 | — | — |
| LMS01 | TV2 | TV1 | P0 | Hoàn thành | 2026-11-30 | 2026-12-01 | — | — |
| FIN01 | TV3 | TV2 | P0 | Hoàn thành | 2026-11-30 | 2026-12-01 | — | — |
| NOT01 | TV3 | TV1 | P1 | Hoàn thành | 2026-12-01 | 2026-12-01 | — | — |
| RUN01 | TV3 | TV2 | P0 | Hoàn thành | 2026-11-30 | 2026-12-01 | — | — |
| M02 | ALL | ALL | P1 | Hoàn thành | 2026-12-01 | 2026-12-01 | — | — |
| LOG01 | TV3 | TV2 | P1 | Hoàn thành | 2026-12-02 | 2026-12-02 | — | — |
| E2E00 | TV3 | TV1 | P0 | Hoàn thành | 2026-12-02 | 2026-12-02 | — | — |
| P2P01 | TV1 | TV2 | P0 | Hoàn thành | 2026-12-01 | 2026-12-02 | — | — |
| HUB01 | TV2 | TV1 | P0 | Hoàn thành | 2026-12-01 | 2026-12-02 | — | — |
| MAP01 | TV2 | TV3 | P0 | Hoàn thành | 2026-12-02 | 2026-12-03 | — | — |
| CLI01 | TV1 | TV2 | P0 | Hoàn thành | 2026-12-02 | 2026-12-03 | — | — |
| DUP01 | TV3 | TV2 | P1 | Hoàn thành | 2026-12-02 | 2026-12-03 | — | — |
| E2EP | TV1 | TV3 | P0 | Hoàn thành | 2026-12-02 | 2026-12-03 | — | — |
| E2EH | TV2 | TV3 | P0 | Hoàn thành | 2026-12-03 | 2026-12-03 | — | — |
| M03 | ALL | ALL | P0 | Hoàn thành | 2026-12-03 | 2026-12-03 | — | — |
| EXTP | TV1 | TV3 | P0 | Hoàn thành | 2026-12-04 | 2026-12-04 | — | — |
| EXTH | TV2 | TV1 | P0 | Hoàn thành | 2026-12-04 | 2026-12-04 | — | — |
| CMP01 | TV3 | TV1 | P1 | Chưa bắt đầu | 2026-12-03 | 2026-12-04 | — | — |
| M04 | ALL | ALL | P0 | Đang xử lý | 2026-12-04 | 2026-12-04 | CMP01 | CMP01 |
| FAILP | TV1 | TV3 | P1 | Hoàn thành | 2026-12-05 | 2026-12-05 | — | — |
| FAILH | TV2 | TV3 | P0 | Chưa bắt đầu | 2026-12-05 | 2026-12-05 | — | — |
| ENV01 | TV2 | TV3 | P1 | Chưa bắt đầu | 2026-12-04 | 2026-12-05 | — | — |
| GUIDE01 | TV3 | TV2 | P1 | Chưa bắt đầu | 2026-12-04 | 2026-12-05 | — | ENV01, FAILH |
| OPT01 | ALL | ALL | P2 | Chưa bắt đầu | 2026-12-06 | 2026-12-06 | M06 | M06 |
| REP01 | TV1 | TV2 | P1 | Hoàn thành | 2026-12-05 | 2026-12-06 | — | — |
| REP02 | TV2 | TV3 | P1 | Chưa bắt đầu | 2026-12-05 | 2026-12-06 | — | — |
| REP03 | TV3 | TV2 | P1 | Chưa bắt đầu | 2026-12-05 | 2026-12-06 | — | CMP01, FAILH |
| M05 | ALL | ALL | P0 | Đang xử lý | 2026-12-06 | 2026-12-06 | GUIDE01, FAILH, ENV01 | GUIDE01, FAILH, ENV01 |
| FINAL01 | TV3 | TV1 | P0 | Chưa bắt đầu | 2026-12-06 | 2026-12-07 | — | REP02, REP03, M05 |
| QA01 | TV2 | TV1 | P1 | Chưa bắt đầu | 2026-12-06 | 2026-12-07 | — | REP02, REP03, M05 |
| PACK01 | TV1 | TV2 | P0 | Chưa bắt đầu | 2026-12-07 | 2026-12-07 | FINAL01, M05 | FINAL01, M05 |
| M06 | ALL | ALL | P0 | Chưa bắt đầu | 2026-12-07 | 2026-12-07 | PACK01, QA01 | PACK01, QA01 |
| SUB01 | TV1 | TV3 | P0 | Chưa bắt đầu | 2026-12-08 | 2026-12-08 | M06 | M06 |

Việc chưa đủ đầu vào nghiệm thu có thể chuẩn bị phần độc lập. Chỉ chốt kết quả sau khi đủ sản phẩm và bằng chứng; các nhánh độc lập tiếp tục theo phân công.

Cập nhật: `python scripts/analyze_plan.py`. Dùng `--as-of YYYY-MM-DD` khi cần giữ một ngày rà soát cố định. Script không sửa kế hoạch, trạng thái, workbook hoặc Git.
