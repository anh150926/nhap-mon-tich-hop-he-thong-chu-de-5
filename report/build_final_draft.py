"""Assemble the six reviewed chapter files into a clearly marked FINAL01 draft.

Authoring dependencies: python-docx and Pillow in a separate document environment.
Microsoft Word is used separately to refresh the TOC and export the PDF.
"""
from __future__ import annotations

import json
import re
import textwrap
from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from PIL import Image, ImageDraw, ImageFont

REPORT = Path(__file__).resolve().parent
ROOT = REPORT.parent
CHAPTERS = [REPORT / "chapters" / f"{n:02d}_{name}.md" for n, name in (
    (1, "bai_toan"), (2, "co_so_ly_thuyet"), (3, "thiet_ke_chung"),
    (4, "trien_khai_hai_kien_truc"), (5, "kiem_thu_so_sanh"),
    (6, "ket_luan"),
)]
IMAGES = REPORT / "images"
OUT_MD = REPORT / "BAO_CAO_CHU_DE_5_FINAL_DRAFT.md"
OUT_DOCX = REPORT / "BAO_CAO_CHU_DE_5_FINAL_DRAFT.docx"
FONT = "Times New Roman"


def plain(text: str) -> str:
    text = re.sub(r"!\[([^]]*)\]\(([^)]+)\)", r"\1", text)
    text = re.sub(r"\[([^]]+)\]\(([^)]+)\)", r"\1", text)
    return text.replace("**", "").replace("__", "").replace("`", "").replace("*", "")


def make_sequence_figures() -> list[tuple[str, Path]]:
    source = (ROOT / "docs" / "diagrams" / "sequence_p2p_vs_hub.mmd").read_text(encoding="utf-8")
    participants = dict(re.findall(r"^\s*participant\s+(\w+)\s+as\s+(.+)$", source, re.M))
    participants["Client"] = "Client"
    scenarios: list[dict[str, object]] = []
    current: dict[str, object] | None = None
    for line in source.splitlines():
        match = re.match(r"\s*opt\s+(.+)", line)
        if match:
            current = {"title": match.group(1), "messages": [], "notes": []}
            scenarios.append(current)
            continue
        if current is None:
            continue
        if re.match(r"\s*end\s*$", line):
            current = None
            continue
        message = re.match(r"\s*(\w+)(->>|-->>|--x)(\w+):\s*(.+)", line)
        if message:
            current["messages"].append(message.groups())
            continue
        note = re.match(r"\s*Note(?:\s+over\s+[^:]+)?:\s*(.+)", line)
        if note:
            current["notes"].append(note.group(1))

    if len(scenarios) != 7:
        raise ValueError(f"Expected seven sequence scenarios, found {len(scenarios)}")

    font_path = Path("C:/Windows/Fonts/times.ttf")
    bold_path = Path("C:/Windows/Fonts/timesbd.ttf")
    if not font_path.is_file() or not bold_path.is_file():
        raise FileNotFoundError("Times New Roman fonts are required to render the sequence figures")
    regular = ImageFont.truetype(str(font_path), 28)
    bold = ImageFont.truetype(str(bold_path), 32)
    small = ImageFont.truetype(str(font_path), 26)
    IMAGES.mkdir(exist_ok=True)
    figures = []

    for scenario in scenarios:
        title = str(scenario["title"])
        hub = "Hub" in title
        aliases = ["Client", "A", "H", "L", "F", "N"] if hub else ["Client", "A", "L", "F", "N"]
        labels = [participants.get(alias, alias) for alias in aliases]
        width, margin = 1600, 100
        spacing = (width - 2 * margin) / (len(aliases) - 1)
        x_positions = {alias: int(margin + i * spacing) for i, alias in enumerate(aliases)}
        messages = scenario["messages"]
        notes = scenario["notes"]
        note_lines = sum(max(1, len(textwrap.wrap(str(note), 78))) for note in notes)
        height = 190 + len(messages) * 74 + note_lines * 43 + 50
        image = Image.new("RGB", (width, height), "white")
        draw = ImageDraw.Draw(image)
        draw.text((margin, 24), title, font=bold, fill="black")
        top, bottom = 105, height - 35

        for alias, label in zip(aliases, labels):
            x = x_positions[alias]
            box = draw.textbbox((0, 0), label, font=small)
            box_width = box[2] - box[0]
            draw.rounded_rectangle((x - box_width // 2 - 20, top - 8,
                                    x + box_width // 2 + 20, top + 44),
                                   radius=8, outline="black", width=3, fill="white")
            draw.text((x - box_width // 2, top), label, font=small, fill="black")
            y = top + 55
            while y < bottom:
                draw.line((x, y, x, min(y + 12, bottom)), fill="#555555", width=2)
                y += 22

        row_y = top + 100
        for sender, arrow, receiver, label in messages:
            if sender not in x_positions or receiver not in x_positions:
                raise ValueError(f"Unknown sequence participant in {title}: {sender}/{receiver}")
            x1, x2 = x_positions[sender], x_positions[receiver]
            direction = 1 if x2 > x1 else -1
            start, end = x1 + direction * 14, x2 - direction * 14
            if arrow == "-->>":
                x = start
                while (x < end if direction > 0 else x > end):
                    next_x = x + direction * 18
                    draw.line((x, row_y, min(next_x, end) if direction > 0 else max(next_x, end), row_y),
                              fill="black", width=3)
                    x += direction * 30
            else:
                draw.line((start, row_y, end, row_y), fill="black", width=3)
            if arrow == "--x":
                draw.line((end - 10, row_y - 10, end + 10, row_y + 10), fill="black", width=3)
                draw.line((end - 10, row_y + 10, end + 10, row_y - 10), fill="black", width=3)
            else:
                draw.polygon([(end, row_y), (end - direction * 18, row_y - 10),
                              (end - direction * 18, row_y + 10)], fill="black")
            label_width = draw.textbbox((0, 0), label, font=regular)[2]
            label_x = max(margin, min((x1 + x2 - label_width) // 2, width - margin - label_width))
            draw.text((label_x, row_y - 38), label, font=regular, fill="black")
            row_y += 74

        for note in notes:
            for line in textwrap.wrap(str(note), 78):
                draw.rounded_rectangle((margin, row_y - 4, width - margin, row_y + 37),
                                       radius=6, outline="black", width=2, fill="#f7f7f7")
                draw.text((margin + 12, row_y), line, font=small, fill="black")
                row_y += 43

        path = IMAGES / f"sequence_{re.match(r'TC-\d+', title).group(0).lower()}.png"
        image.save(path)
        figures.append((title, path))
    return figures


def reference_entries() -> list[str]:
    result: list[str] = []
    seen_urls: set[str] = set()
    for path in CHAPTERS:
        in_refs = False
        for line in path.read_text(encoding="utf-8-sig").splitlines():
            if re.match(r"^##\s+(Tài liệu tham khảo|Nguồn)\s*$", line.strip()):
                in_refs = True
                continue
            if in_refs and line.startswith("## "):
                in_refs = False
            if not in_refs or not re.match(r"^\[\d+\]", line.strip()):
                continue
            urls = re.findall(r"https?://\S+", line)
            key = urls[0].rstrip(".,") if urls else line.strip()
            if key not in seen_urls:
                seen_urls.add(key)
                result.append(rewrite_links(path, line.strip()))
    return result


def body_lines(path: Path) -> list[str]:
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    result: list[str] = []
    in_refs = False
    for line in lines:
        if re.match(r"^##\s+(Tài liệu tham khảo|Nguồn)\s*$", line.strip()):
            in_refs = True
            continue
        if in_refs and line.startswith("## "):
            in_refs = False
        if not in_refs:
            result.append(line)
    return result


def rewrite_links(path: Path, text: str) -> str:
    def replace(match: re.Match[str]) -> str:
        image, label, target = match.group(1), match.group(2), match.group(3)
        if target.startswith("#") or re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", target):
            return match.group(0)
        target_path, marker, fragment = target.partition("#")
        resolved = (path.parent / target_path).resolve()
        try:
            relative = Path(__import__("os").path.relpath(resolved, REPORT)).as_posix()
        except ValueError:
            return match.group(0)
        return f"{image}[{label}]({relative}{marker}{fragment})"
    return re.sub(r"(!?)\[([^]]*)\]\(([^)]+)\)", replace, text)


def write_markdown(figures: list[tuple[str, Path]]) -> None:
    parts = [
        "# So sánh kiến trúc Point-to-Point và Hub-and-Spoke trong EAI",
        "",
        "> **BẢN DỰ THẢO FINAL01 — CHƯA NGHIỆM THU M05.** Số liệu và kết luận bám theo bằng chứng được dẫn. "
        "M05 còn chờ cross-check thực tế của cả nhóm; bản này chưa phải bản nộp cuối.",
        "",
        "**Học phần:** RIPT1305 · **Lớp:** RIPT1305-20261-02 · **Nhóm:** 16 · **Chủ đề:** 05",
        "**Giảng viên:** TS. Nguyễn Huy Trung",
        "",
        "## Lời mở đầu",
        "",
        "Báo cáo so sánh tích hợp Point-to-Point và Hub-and-Spoke qua nghiệp vụ đăng ký học phần. "
        "Các nhận xét giới hạn trong mã nguồn, dữ liệu giả lập và những lượt kiểm thử có dẫn chứng; "
        "suite test không được diễn giải thành số giao dịch thật hay benchmark.",
        "",
        "Bản này ghép sáu chương hiện có. Kết quả cài sạch/các cấu hình hiện xác nhận trên một môi trường; "
        "chưa thay cho M05 cross-check của từng thành viên. Vì vậy đây là bản để TV1 rà soát, không phải PDF "
        "được nghiệm thu hoặc xác nhận đã nộp.",
        "",
        "## Mục lục",
        "",
    ]
    for number, name in enumerate(("Bài toán, mục tiêu và phạm vi", "EAI, hai kiến trúc và tiêu chí so sánh",
                                   "Thiết kế chung", "Triển khai hai kiến trúc và mở rộng",
                                   "Kiểm thử, bằng chứng và so sánh",
                                   "Kết luận, hạn chế, hướng cải tiến và AI"), 1):
        heading = plain(CHAPTERS[number - 1].read_text(encoding="utf-8-sig").splitlines()[0].lstrip("# "))
        slug = re.sub(r"[^\w-]", "", heading.lower().replace(" ", "-"), flags=re.UNICODE)
        parts.append(f"{number}. [{name}](#{slug})")
    parts.append("")
    for index, path in enumerate(CHAPTERS):
        parts.extend(["", rewrite_links(path, "\n".join(body_lines(path))).strip()])
        if index == 3:
            parts.extend(["", "### Hình: các luồng trong sequence diagram REP03", ""])
            for title, image in figures:
                rel = image.relative_to(REPORT).as_posix()
                parts.append(f"![{title}]({rel})")
                parts.append("")
    parts.extend(["", "# Tài liệu tham khảo", ""])
    parts.extend(reference_entries())
    parts.extend([
        "",
        "# Phụ lục A. Payload minh họa",
        "",
        "Payload sau là dữ liệu giả lập dùng để giải thích schema, không phải response mới của một lượt test.",
        "",
        "```json",
        (ROOT / "data" / "examples" / "academic_event.json").read_text(encoding="utf-8-sig").strip(),
        "```",
        "",
        "# Phụ lục B. Lệnh tái lập",
        "",
        "Từ PowerShell tại thư mục gốc repo, dùng Python 3.12 và thiết lập UTF-8 nếu đường dẫn có dấu:",
        "",
        "```powershell",
        "$env:PYTHONIOENCODING = 'utf-8'",
        "python -m venv .venv",
        r".\.venv\Scripts\python.exe -m pip install --upgrade pip",
        r".\.venv\Scripts\python.exe -m pip install -r requirements.txt",
        r".\.venv\Scripts\python.exe -m pip check",
        r".\.venv\Scripts\python.exe scripts\run_scenarios.py --profile p2p_3app",
        r".\.venv\Scripts\python.exe scripts\run_scenarios.py --profile hub_3app",
        r".\.venv\Scripts\python.exe scripts\run_scenarios.py --profile p2p_4app",
        r".\.venv\Scripts\python.exe scripts\run_scenarios.py --profile hub_4app",
        r".\.venv\Scripts\python.exe -m pytest -q",
        r".\.venv\Scripts\python.exe scripts\run_dup01.py",
        r".\.venv\Scripts\python.exe -m pytest -q tests\test_e2e_hub_failh.py",
        "```",
        "",
        "Các lệnh trên nêu quy trình đã chạy trong các lượt có dẫn chứng; chúng không khẳng định người đọc "
        "đã chạy thành công trên máy của mình.",
        "",
        "# Phụ lục C. Bằng chứng và giới hạn nghiệm thu",
        "",
        "- Bản ghép: 282 test, không lỗi/bỏ qua, venv mới và pip check đạt: "
        "[run.json](../evidence/git_sync_20261204/run.json).",
        "- GUIDE01 trên Windows/Python 3.12.6: 237 test, bốn smoke, DUP01 và hai test FAILH: "
        "[evidence](../evidence/GUIDE01_validation_20261204_1918/).",
        "- Đối soát CMP01 bốn cấu hình: [bảng và nguồn](connection_counts.md).",
        "- M05 chưa được xác nhận trên ba thành viên/máy; bản này phải được TV1 rà soát trước khi phát hành.",
        "",
        "Nguồn diagram: [Mermaid sequence](../docs/diagrams/sequence_p2p_vs_hub.mmd).",
        "",
    ])
    OUT_MD.write_text("\n".join(parts), encoding="utf-8")


def set_font(run, size=13, bold=None, name=FONT):
    run.font.name = name
    run.font.size = Pt(size)
    run.font.color.rgb = RGBColor(0, 0, 0)
    if bold is not None:
        run.bold = bold
    rpr = run._element.get_or_add_rPr()
    fonts = rpr.rFonts
    if fonts is None:
        fonts = OxmlElement("w:rFonts")
        rpr.insert(0, fonts)
    for attr in ("ascii", "hAnsi", "eastAsia", "cs"):
        fonts.set(qn(f"w:{attr}"), name)


def add_page_field(paragraph):
    run = paragraph.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instruction = OxmlElement("w:instrText")
    instruction.set(qn("xml:space"), "preserve")
    instruction.text = " PAGE "
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.extend([begin, instruction, end])


def add_toc_field(paragraph):
    run = paragraph.add_run()
    for kind, text in (("begin", None), (None, ' TOC \\o "1-3" \\h \\z \\u '),
                       ("separate", None), (None, "Cập nhật mục lục trong Microsoft Word."),
                       ("end", None)):
        if kind:
            element = OxmlElement("w:fldChar")
            element.set(qn("w:fldCharType"), kind)
        else:
            element = OxmlElement("w:instrText" if text.startswith(" TOC") else "w:t")
            element.text = text
        run._r.append(element)


def add_table(doc, rows):
    table = doc.add_table(rows=1, cols=len(rows[0]))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = True
    for row_index, values in enumerate(rows):
        cells = table.rows[0].cells if row_index == 0 else table.add_row().cells
        if row_index == 0:
            trpr = table.rows[0]._tr.get_or_add_trPr()
            repeat = OxmlElement("w:tblHeader")
            trpr.append(repeat)
        for cell, value in zip(cells, values):
            cell.text = plain(value)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            shading = OxmlElement("w:shd")
            shading.set(qn("w:fill"), "FFFFFF")
            cell._tc.get_or_add_tcPr().append(shading)
            for paragraph in cell.paragraphs:
                paragraph.paragraph_format.first_line_indent = Cm(0)
                paragraph.paragraph_format.line_spacing = 1.1
                for run in paragraph.runs:
                    set_font(run, 13, bold=(row_index == 0))
    return table


def add_picture(doc, path: Path, caption: str):
    with Image.open(path) as image:
        width_px, height_px = image.size
    width_cm = 16.0
    height_cm = width_cm * height_px / width_px
    if height_cm > 22:
        width_cm *= 22 / height_cm
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.first_line_indent = Cm(0)
    paragraph.paragraph_format.keep_together = True
    paragraph.paragraph_format.keep_with_next = True
    paragraph.add_run().add_picture(str(path), width=Cm(width_cm))
    caption_paragraph = doc.add_paragraph(caption)
    caption_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    caption_paragraph.paragraph_format.first_line_indent = Cm(0)
    caption_paragraph.paragraph_format.keep_together = True


def add_chapter(doc, path: Path):
    lines = body_lines(path)
    index = 0
    while index < len(lines):
        line = lines[index].strip()
        if not line or line == "---" or line.startswith("Chủ trì:"):
            index += 1
            continue
        if line.startswith("|"):
            block = []
            while index < len(lines) and lines[index].lstrip().startswith("|"):
                cells = [part.strip() for part in lines[index].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-+:?", part.replace(" ", "")) for part in cells):
                    block.append(cells)
                index += 1
            if block:
                add_table(doc, block)
            continue
        image = re.fullmatch(r"!\[([^]]+)\]\(([^)]+)\)", line)
        if image:
            target = (path.parent / image.group(2)).resolve()
            if not target.is_file():
                raise FileNotFoundError(f"Image in {path.name} not found: {target}")
            add_picture(doc, target, image.group(1))
            index += 1
            continue
        heading = re.match(r"^(#{1,3})\s+(.+)", line)
        if heading:
            level = len(heading.group(1))
            paragraph = doc.add_heading(plain(heading.group(2)), level)
            paragraph.paragraph_format.first_line_indent = Cm(0)
            if level == 1 and len(doc.paragraphs) > 1:
                paragraph.paragraph_format.page_break_before = True
            index += 1
            continue
        if line.startswith("```"):
            index += 1
            while index < len(lines) and not lines[index].startswith("```"):
                paragraph = doc.add_paragraph()
                paragraph.paragraph_format.first_line_indent = Cm(0)
                paragraph.paragraph_format.line_spacing = 1.05
                set_font(paragraph.add_run(lines[index]), 13)
                index += 1
            index += 1
            continue
        if line.startswith(">"):
            line = line.lstrip("> ").strip()
        if line.startswith("- ") or line.startswith("* "):
            paragraph = doc.add_paragraph(style="List Bullet")
            paragraph.paragraph_format.first_line_indent = Cm(0)
            set_font(paragraph.add_run(plain(line[2:])))
        elif re.match(r"^\d+\.\s", line):
            paragraph = doc.add_paragraph()
            paragraph.paragraph_format.left_indent = Cm(0.65)
            paragraph.paragraph_format.first_line_indent = Cm(-0.65)
            set_font(paragraph.add_run(plain(line)))
        else:
            paragraph = doc.add_paragraph()
            paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            set_font(paragraph.add_run(plain(line)))
        index += 1


def build_docx(figures: list[tuple[str, Path]]) -> None:
    doc = Document()
    section = doc.sections[0]
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2)
    section.bottom_margin = Cm(2)
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2)
    section.different_first_page_header_footer = True
    for style_name in ("Normal", "List Bullet", "List Number"):
        style = doc.styles[style_name]
        style.font.name = FONT
        style.font.size = Pt(13)
        style.font.color.rgb = RGBColor(0, 0, 0)
        style.paragraph_format.line_spacing = 1.3
        style.paragraph_format.space_after = Pt(6)
    for name, size in (("Title", 24), ("Heading 1", 16), ("Heading 2", 14), ("Heading 3", 13)):
        style = doc.styles[name]
        style.font.name = FONT
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor(0, 0, 0)
        style.paragraph_format.keep_with_next = True

    cover = doc.add_paragraph()
    cover.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cover.paragraph_format.first_line_indent = Cm(0)
    cover.add_run().add_picture(str(REPORT / "assets" / "ptit_logo.png"), height=Cm(2.2))
    cover.add_run("    ")
    cover.add_run().add_picture(str(REPORT / "assets" / "ript_logo.png"), height=Cm(2.2))
    for text, size, bold in (
        ("HỌC VIỆN CÔNG NGHỆ BƯU CHÍNH VIỄN THÔNG", 14, True),
        ("VIỆN KHOA HỌC KỸ THUẬT BƯU ĐIỆN", 13, True),
        ("BÁO CÁO BÀI TẬP LỚN", 24, True),
        ("NHẬP MÔN TÍCH HỢP HỆ THỐNG", 17, True),
        ("CHỦ ĐỀ 05", 16, True),
        ("SO SÁNH KIẾN TRÚC POINT-TO-POINT\\nVÀ HUB-AND-SPOKE TRONG EAI", 16, True),
    ):
        paragraph = doc.add_paragraph()
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        paragraph.paragraph_format.first_line_indent = Cm(0)
        set_font(paragraph.add_run(text.replace("\\n", "\n")), size, bold)
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.first_line_indent = Cm(0)
    set_font(paragraph.add_run("DỰ THẢO FINAL01 — CHƯA NGHIỆM THU M05"), 13, True)
    for text in ("Giảng viên hướng dẫn: TS. Nguyễn Huy Trung",
                 "Lớp: RIPT1305-20261-02", "Nhóm: 16"):
        paragraph = doc.add_paragraph()
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        paragraph.paragraph_format.first_line_indent = Cm(0)
        set_font(paragraph.add_run(text))
    paragraph = doc.add_paragraph("Hà Nội, tháng 12 năm 2026")
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.first_line_indent = Cm(0)

    doc.add_page_break()
    doc.add_heading("LỜI MỞ ĐẦU", 1)
    for text in (
        "Báo cáo so sánh tích hợp Point-to-Point và Hub-and-Spoke qua nghiệp vụ đăng ký học phần. "
        "Academic tiếp nhận đăng ký; LMS ghi danh; Finance tự tra đơn giá và lập hóa đơn; Notification "
        "chỉ ghi nhận thông báo giả lập.",
        "Nhóm đối chiếu vị trí mapping/routing, số quan hệ và POST nghiệp vụ, phạm vi thay đổi khi mở rộng, "
        "cùng hành vi khi một đích hoặc Hub gặp lỗi. Kết luận chỉ dựa vào source, API response, dữ liệu và "
        "evidence có dẫn; các lượt test và thời gian suite không được coi là benchmark.",
        "Đây là bản dự thảo để TV1 rà soát. M05 cross-check trên từng thành viên/máy chưa hoàn tất; "
        "bản này chưa phải PDF nghiệm thu hoặc bản đã nộp. Danh sách thành viên chưa được cung cấp đầy đủ, "
        "nên bìa chỉ ghi số nhóm, không tự điền tên hay mã sinh viên.",
    ):
        paragraph = doc.add_paragraph(text)
        paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    doc.add_page_break()
    doc.add_heading("MỤC LỤC", 1)
    add_toc_field(doc.add_paragraph())

    for index, path in enumerate(CHAPTERS):
        add_chapter(doc, path)
        if index == 3:
            heading = doc.add_heading("Sequence diagram REP03", 2)
            heading.paragraph_format.first_line_indent = Cm(0)
            paragraph = doc.add_paragraph(
                "Các sơ đồ dưới đây được dựng từ nguồn Mermaid; mỗi hình là một kịch bản riêng. "
                "TC-05/07 phản ánh lỗi Hub/Finance đã được kiểm tra, không phải benchmark."
            )
            paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            paragraph.paragraph_format.keep_with_next = True
            for title, image in figures:
                add_picture(doc, image, title)

    doc.add_page_break()
    doc.add_heading("TÀI LIỆU THAM KHẢO", 1)
    for ref in reference_entries():
        paragraph = doc.add_paragraph(plain(ref))
        paragraph.paragraph_format.first_line_indent = Cm(0)
        paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT

    doc.add_page_break()
    doc.add_heading("PHỤ LỤC", 1)
    doc.add_heading("Phụ lục A. Payload minh họa", 2)
    paragraph = doc.add_paragraph(
        "Payload giả lập từ data/examples/academic_event.json; không phải response mới của một lượt test."
    )
    paragraph.paragraph_format.first_line_indent = Cm(0)
    payload = json.loads((ROOT / "data" / "examples" / "academic_event.json").read_text(encoding="utf-8-sig"))
    for line in json.dumps(payload, ensure_ascii=False, indent=2).splitlines():
        paragraph = doc.add_paragraph()
        paragraph.paragraph_format.first_line_indent = Cm(0)
        paragraph.paragraph_format.line_spacing = 1.0
        set_font(paragraph.add_run(line), 13)
    doc.add_heading("Phụ lục B. Lệnh tái lập và bằng chứng", 2)
    for text in (
        "Môi trường: Windows 11, Python 3.12.6 cho lượt GUIDE01; bản ghép 282 test dùng môi trường riêng ghi trong run.json.",
        "Bản ghép: 282 test, 0 lỗi/skip trong venv mới; đây là lượt riêng, không cộng với suite GUIDE01 237 test.",
        "GUIDE01: bốn profile smoke, suite, DUP01, FAILH, demo Hub4 và reset có bằng chứng trong evidence/GUIDE01_validation_20261204_1918/.",
        "M05: chưa xác nhận ba thành viên tự chạy trên máy riêng. Cần bổ sung checklist và review TV1 trước khi bỏ nhãn dự thảo.",
        "Các lệnh chạy lại và nguồn sequence Mermaid được lưu trong repo; reset chỉ tác động DB demo của profile đã chọn.",
    ):
        paragraph = doc.add_paragraph(style="List Bullet")
        paragraph.paragraph_format.first_line_indent = Cm(0)
        set_font(paragraph.add_run(text))

    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer.paragraph_format.first_line_indent = Cm(0)
    set_font(footer.add_run("Dự thảo FINAL01 · Chưa nghiệm thu M05 · Trang "), 9)
    add_page_field(footer)
    section.first_page_footer.paragraphs[0].clear()
    update = OxmlElement("w:updateFields")
    update.set(qn("w:val"), "true")
    doc.settings.element.append(update)
    doc.core_properties.title = "So sánh kiến trúc Point-to-Point và Hub-and-Spoke trong EAI"
    doc.core_properties.subject = "Dự thảo FINAL01 — Nhóm 16, Chủ đề 05"
    doc.core_properties.author = "Nhóm 16"
    doc.save(OUT_DOCX)


def main() -> None:
    figures = make_sequence_figures()
    write_markdown(figures)
    build_docx(figures)
    print("Markdown: report/BAO_CAO_CHU_DE_5_FINAL_DRAFT.md")
    print("DOCX: report/BAO_CAO_CHU_DE_5_FINAL_DRAFT.docx")
    print(f"Sequence figures: {len(figures)}")


if __name__ == "__main__":
    main()
