# Bằng chứng rà soát ghép nối — 01/12/2026

- member_findings.json: probe source Hub/LMS bằng dispatcher mock, HTTP MockTransport và SQLite tạm. Có hash source và danh sách finding chưa xử lý; không phải baseline thật hoặc test pytest đã pass. Script tái hiện: docs/review/probe_integration_gaps.py.
- newman.txt/newman.json: chạy collection P2P v2.1 thật với Academic/LMS trên localhost, Finance không có dịch vụ; 7 request, 7 post-response test đạt. Không kiểm tra hóa đơn thật/Notification nên không nghiệm thu E2EP.
- profile_checks.json: nạp bốn profile bằng Set-DemoProfile.ps1, đối chiếu URL alias và DB path của Academic/LMS. Không chứng minh profile bốn app đã có adapter/route.

Các port/UUID trong Newman là giá trị tạm của lần chạy. Dữ liệu ví dụ trong data/examples có nhãn khác và không được xem là response của lần chạy này. Số test Python và JUnit nằm trong evidence/academic_core_20261201.

Trạng thái và việc cần sửa xem [TV2](../../docs/BO_SUNG_TV2.md), [TV3](../../docs/BO_SUNG_TV3.md), cách chạy chung xem [hướng dẫn ghép nối](../../docs/HUONG_DAN_GHEP_NOI.md). Hai module thành viên chưa được tự sửa hoặc tự đánh dấu nghiệm thu trong lần rà soát.
