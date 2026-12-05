# Báo cáo và nội dung bàn giao

TV1/TV2/TV3 chủ trì theo chương; TV3 đã ghép bản dự thảo FINAL01 ở [bản Word](BAO_CAO_CHU_DE_5_FINAL_DRAFT.docx) và [bản Markdown](BAO_CAO_CHU_DE_5_FINAL_DRAFT.md). Không ghi đè bản TV1 hay gắn nhãn nghiệm thu khi M05/review còn thiếu.

Bìa cập nhật theo ảnh mẫu TV1: khung hoa lá ở bốn góc, logo PTIT và logo RIPT có chữ RIPT; **TS. Nguyễn Huy Trung**, lớp **RIPT1305-20261-02**, **nhóm 16, chủ đề 5**. [Kiểm tra bản Word sau đổi bìa](../evidence/report_cover_update_20261204/report_format.json). Bản mở nhanh nằm trong NOP_BAI/03_BAO_CAO_TV1; các phần TV2/TV3 vẫn chờ theo phân công.

- [Bản Word TV1](BAO_CAO_CHU_DE_5_TV1_DRAFT.docx) là bản nền, không bị ghi đè. [Bản FINAL01 dự thảo](BAO_CAO_CHU_DE_5_FINAL_DRAFT.docx) dùng builder [build_final_draft.py](build_final_draft.py); chạy `python report\build_final_draft.py`, rồi `powershell -ExecutionPolicy Bypass -File report\finalize_final_draft.ps1` để áp khung bìa, cập nhật TOC và xuất PDF dự thảo. Kiểm tra PDF trước khi phát hành. [Quy cách bắt buộc khi ghép](QUY_CACH_BAO_CAO.md).
- TV1/REP01: chương 1–2, hình P2P đã kiểm chứng và phần P2P gửi chương 4 đã chốt kỹ thuật; xem [contribution](contributions/p2p_implementation.md).
- TV2/REP02 và TV3/REP03: nội dung đã được ghép vào bản dự thảo; chưa thay cho review nhóm/M05.
- [connection_counts.md](connection_counts.md) đã được review CMP01, có đối soát đủ bốn cấu hình ngày 03/12. Phần đối chiếu baseline TV1 ở [tv1_baseline_comparison.md](contributions/tv1_baseline_comparison.md) không thay CMP01.
- [Đề cương](DE_CUONG_BAO_CAO.md) quy định cấu trúc; PDF nghiệm thu và FINAL01 bản cuối vẫn chờ đủ review/M05 và kiểm tra trình bày.

Không tạo PDF/DOCX rỗng hoặc ghi số liệu Hub 4-app trước khi có bằng chứng. Các bộ PNG/SVG/Mermaid là nguồn và định dạng xuất của cùng sơ đồ, không phải file rác.


Rà soát sâu bổ sung 04/12: [lỗi đã sửa, bằng chứng mới và phần còn chờ](../docs/RA_SOAT_SAU_TOAN_BO_20261204.md). Giữ nguyên phân công và trạng thái các việc chưa bàn giao.
