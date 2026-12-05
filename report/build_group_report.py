"""Build the group's report from its reviewed Markdown source.

Authoring uses python-docx/Pillow from the Codex document runtime, independently
of the backend environment. Word updates fields and exports the companion PDF.
"""
from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION_START
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from PIL import Image

HERE = Path(__file__).resolve().parent
SOURCE = HERE / 'BAO_CAO_TONG_NHOM16_CHUDE05.md'
OUTPUT = SOURCE.with_suffix('.docx')
FONT = 'Times New Roman'
TABLE_NAMES = {
    '1': ['Các sản phẩm đã thực hiện', 'Tiêu chí và căn cứ đánh giá'],
    '2': ['Các phong cách tích hợp theo yêu cầu nghiệp vụ',
          'Các chiều phụ thuộc trong hai kiến trúc',
          'Số quan hệ theo các mô hình lý thuyết', 'Cơ sở đối chiếu hai kiến trúc'],
    '3': ['Yêu cầu và điều kiện kiểm chứng', 'Ranh giới và quyền sở hữu dữ liệu',
          'Tóm tắt hợp đồng API', 'Ánh xạ dữ liệu tới từng ứng dụng'],
    '4': ['Các thành phần mã và chức năng đã triển khai',
          'Cổng và tệp dữ liệu mặc định', 'Kết quả một giao dịch Hub bốn ứng dụng'],
    '5': ['Kết quả các tình huống kiểm tra', 'Dữ liệu quan sát ở bốn cấu hình',
          'Các trường đối soát dữ liệu', 'Quan hệ và POST nghiệp vụ của bốn cấu hình',
          'Phạm vi thay đổi khi thêm Notification', 'Ma trận đánh giá hai kiến trúc'],
    'A': ['Các trường phản hồi cần đối soát'],
    'C': ['Chỉ mục hồ sơ bằng chứng', 'Phân công sản phẩm của nhóm'],
}


def font(run, size=13, bold=None):
    run.font.name = FONT
    run.font.size = Pt(size)
    run.font.color.rgb = RGBColor(0, 0, 0)
    if bold is not None:
        run.bold = bold
    rpr = run._element.get_or_add_rPr()
    fonts = rpr.rFonts
    if fonts is None:
        fonts = OxmlElement('w:rFonts')
        rpr.insert(0, fonts)
    for key in ('ascii', 'hAnsi', 'eastAsia', 'cs'):
        fonts.set(qn('w:' + key), FONT)
    rpr.append(OxmlElement('w:lang'))
    rpr[-1].set(qn('w:val'), 'vi-VN')


def field(paragraph, instruction, placeholder=''):
    run = paragraph.add_run()
    font(run)
    for kind, text in (('begin', None), (None, ' ' + instruction + ' '),
                       ('separate', None), (None, placeholder), ('end', None)):
        node = OxmlElement('w:fldChar' if kind else ('w:instrText' if text.strip() == instruction else 'w:t'))
        if kind:
            node.set(qn('w:fldCharType'), kind)
        else:
            node.text = text
            node.set(qn('xml:space'), 'preserve')
        run._r.append(node)


def style(doc, name, size, bold=False, spacing=1.3):
    if name not in doc.styles:
        doc.styles.add_style(name, 1)
    item = doc.styles[name]
    item.font.name = FONT
    item.font.size = Pt(size)
    item.font.bold = bold
    item.font.color.rgb = RGBColor(0, 0, 0)
    rpr = item.element.get_or_add_rPr()
    rfonts = rpr.rFonts
    if rfonts is None:
        rfonts = OxmlElement('w:rFonts')
        rpr.insert(0, rfonts)
    for key in ('ascii', 'hAnsi', 'eastAsia', 'cs'):
        rfonts.set(qn('w:' + key), FONT)
    for key in ('asciiTheme', 'hAnsiTheme', 'eastAsiaTheme', 'cstheme'):
        rfonts.attrib.pop(qn('w:' + key), None)
    item.paragraph_format.line_spacing = spacing
    item.paragraph_format.space_after = Pt(6)
    item.paragraph_format.widow_control = True
    for border in list(item.element.iter(qn('w:pBdr'))):
        border.getparent().remove(border)
    return item


def page_system(section, numbering=None, first=False):
    section.page_width, section.page_height = Cm(21), Cm(29.7)
    section.top_margin = section.bottom_margin = Cm(2)
    section.left_margin, section.right_margin = Cm(2.5), Cm(2)
    section.header_distance, section.footer_distance = Cm(0.8), Cm(1)
    section.different_first_page_header_footer = first
    section.header.is_linked_to_previous = False
    section.footer.is_linked_to_previous = False
    section.first_page_header.is_linked_to_previous = False
    section.first_page_footer.is_linked_to_previous = False
    for part in (section.header, section.footer, section.first_page_header, section.first_page_footer):
        for paragraph in part.paragraphs:
            paragraph.clear()
    if numbering:
        pg = section._sectPr.find(qn('w:pgNumType'))
        if pg is None:
            pg = OxmlElement('w:pgNumType')
            section._sectPr.append(pg)
        pg.set(qn('w:start'), '1')
        pg.set(qn('w:fmt'), numbering)
        footer = section.footer.paragraphs[0]
        footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
        footer.paragraph_format.first_line_indent = Cm(0)
        field(footer, 'PAGE', '1')


def centered(doc, text, size=13, bold=False, before=0, after=6, title=False):
    p = doc.add_paragraph(style='Title' if title else 'Normal')
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.line_spacing = 1.1
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    font(p.add_run(text), size, bold)
    return p


def cover(doc):
    centered(doc, 'HỌC VIỆN CÔNG NGHỆ BƯU CHÍNH VIỄN THÔNG', 14, True, after=4)
    centered(doc, 'VIỆN KHOA HỌC KỸ THUẬT BƯU ĐIỆN', 13, True, after=12)
    logos = centered(doc, '', after=18)
    logos.add_run().add_picture(str(HERE / 'assets/ptit_logo.png'), height=Cm(2.3))
    logos.add_run('      ')
    logos.add_run().add_picture(str(HERE / 'assets/ript_logo.png'), height=Cm(2.3))
    centered(doc, 'BÁO CÁO TỔNG', 24, True, after=8, title=True)
    centered(doc, 'NHẬP MÔN TÍCH HỢP HỆ THỐNG', 17, True, after=16)
    centered(doc, 'CHỦ ĐỀ 05', 16, True, after=8)
    centered(doc, 'SO SÁNH KIẾN TRÚC POINT TO POINT\nVÀ HUB AND SPOKE TRONG EAI', 16, True, after=18)
    centered(doc, 'Giảng viên hướng dẫn  TS. Nguyễn Huy Trung', 13, after=6)
    centered(doc, 'Lớp  RIPT1305-20261-02', 13, after=6)
    centered(doc, 'Nhóm thực hiện  16', 13, True, after=12)
    for name, code in (('Nguyễn Lê Anh', 'B24DCCC020'),
                       ('Nguyễn Quang Hoàng', 'B24DCCC127'),
                       ('Nguyễn Khánh Toàn', 'B24DCCC261')):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.left_indent = Cm(2.3)
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.tab_stops.add_tab_stop(Cm(9.1))
        p.paragraph_format.line_spacing = 1.1
        p.paragraph_format.space_after = Pt(5)
        font(p.add_run(name + '\t' + code))
    centered(doc, 'Hà Nội tháng 12 năm 2026', 13, before=18)


def table(doc, rows, chapter, number):
    if chapter in TABLE_NAMES:
        caption = f'Bảng {chapter}.{number} {TABLE_NAMES[chapter][number - 1]}'
        p = doc.add_paragraph(caption, style='Table Caption')
        p.paragraph_format.keep_with_next = True
    t = doc.add_table(rows=1, cols=len(rows[0]))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    if chapter == 'C' and number == 2:
        widths = [5.0, 3.2, 8.3]
    elif chapter == '3' and number == 4:
        widths = [4.1, 3.6, 3.9, 4.9]
    elif chapter == '5' and number == 2:
        widths = [3.0, 7.7, 2.8, 3.0]
    elif chapter == '1' and number == 1:
        widths = [3.5, 6.5, 6.5]
    elif len(rows[0]) == 4:
        widths = [4.5, 4.0, 4.0, 4.0]
    elif len(rows[0]) == 3:
        widths = [3.8, 6.35, 6.35]
    else:
        widths = [6.0, 10.5]
    for col, width in zip(t.columns, widths):
        col.width = Cm(width)
    props = t._tbl.tblPr
    borders = OxmlElement('w:tblBorders')
    for key in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        border = OxmlElement('w:' + key)
        for attr, val in (('val', 'single'), ('sz', '6'), ('color', '000000')):
            border.set(qn('w:' + attr), val)
        borders.append(border)
    props.append(borders)
    margins = OxmlElement('w:tblCellMar')
    for side, value in (('top', '65'), ('bottom', '65'), ('left', '80'), ('right', '80')):
        node = OxmlElement('w:' + side)
        node.set(qn('w:w'), value)
        node.set(qn('w:type'), 'dxa')
        margins.append(node)
    props.append(margins)
    for i, values in enumerate(rows):
        row = t.rows[0] if i == 0 else t.add_row()
        trpr = row._tr.get_or_add_trPr()
        trpr.append(OxmlElement('w:cantSplit'))
        if i == 0:
            trpr.append(OxmlElement('w:tblHeader'))
        for j, (cell, value) in enumerate(zip(row.cells, values)):
            cell.width = Cm(widths[j])
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            # Allow long field identifiers to wrap at a meaningful boundary.
            cell.text = value.replace('notification_recipient', 'notification_\u200brecipient')
            shd = OxmlElement('w:shd')
            shd.set(qn('w:fill'), 'FFFFFF')
            cell._tc.get_or_add_tcPr().append(shd)
            cell_borders = OxmlElement('w:tcBorders')
            for side in ('top', 'left', 'bottom', 'right'):
                border = OxmlElement('w:' + side)
                for attr, val in (('val', 'single'), ('sz', '6'), ('color', '000000')):
                    border.set(qn('w:' + attr), val)
                cell_borders.append(border)
            cell._tc.get_or_add_tcPr().append(cell_borders)
            for p in cell.paragraphs:
                p.paragraph_format.first_line_indent = Cm(0)
                p.paragraph_format.line_spacing = 1.1
                p.paragraph_format.space_after = Pt(2)
                p.paragraph_format.space_before = Pt(2)
                # Keep the short port reference table on one page.
                p.paragraph_format.keep_with_next = (i == 0 or (chapter == '4' and number == 2 and i < len(rows) - 1))
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                for run in p.runs:
                    font(run, bold=(i == 0))
    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(2)
    spacer.paragraph_format.space_before = Pt(0)
    spacer.paragraph_format.line_spacing = Pt(3)
    font(spacer.add_run(), 3)


def picture(doc, label, target):
    path = (HERE / target).resolve()
    with Image.open(path) as im:
        w, h = im.size
    width = min(16.5, 11.0 * w / h)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(path), width=Cm(width))
    cap = doc.add_paragraph(label, style='Figure Caption')
    cap.paragraph_format.keep_together = True
    cap.paragraph_format.keep_with_next = False
    doc.inline_shapes[-1]._inline.docPr.set('descr', label)


def add_toc(doc):
    p = doc.add_paragraph('Mục lục', style='Front Heading')
    p.paragraph_format.page_break_before = True
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0)
    field(p, 'TOC \\o "1-2" \\h \\z \\u', 'Mục lục')


def build():
    doc = Document()
    normal = style(doc, 'Normal', 13)
    normal.paragraph_format.first_line_indent = Cm(0.75)
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    for name, size in (('Title', 24), ('Heading 1', 16), ('Heading 2', 14), ('Heading 3', 13), ('Front Heading', 16)):
        st = style(doc, name, size, True, 1.15)
        st.paragraph_format.first_line_indent = Cm(0)
        st.paragraph_format.keep_with_next = True
        st.paragraph_format.keep_together = True
        st.paragraph_format.space_before = Pt(10 if name in ('Heading 2', 'Heading 3') else 0)
        st.paragraph_format.space_after = Pt(8)
    doc.styles['Heading 1'].paragraph_format.page_break_before = True
    for name in ('TOC 1', 'TOC 2'):
        st = style(doc, name, 13, False, 1.15)
        st.paragraph_format.space_after = Pt(3)
        st.paragraph_format.first_line_indent = Cm(0)
    for name in ('Table Caption', 'Figure Caption'):
        st = style(doc, name, 13, False, 1.1)
        st.paragraph_format.first_line_indent = Cm(0)
        st.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        st.paragraph_format.space_after = Pt(6)
    st = style(doc, 'Code', 13, False, 1.0)
    st.paragraph_format.first_line_indent = Cm(0)
    st.paragraph_format.space_after = Pt(1)
    st.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    page_system(doc.sections[0], first=True)
    cover(doc)
    front = doc.add_section(WD_SECTION_START.NEW_PAGE)
    page_system(front, 'lowerRoman')
    lines = SOURCE.read_text(encoding='utf-8').splitlines()
    chapter = None
    tables = {}
    code = False
    references = False
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if not line:
            i += 1
            continue
        if line.startswith('```'):
            code = not code
            i += 1
            continue
        if code:
            p = doc.add_paragraph(lines[i], style='Code')
            p.paragraph_format.keep_with_next = i + 1 < len(lines) and not lines[i + 1].startswith('```')
            i += 1
            continue
        heading = re.fullmatch(r'(#{1,3}) (.+)', line)
        if heading:
            level, text = len(heading[1]), heading[2]
            if level == 1 and text == 'Danh mục chữ viết tắt':
                add_toc(doc)
                p = doc.add_paragraph(text, style='Front Heading')
                p.paragraph_format.page_break_before = True
            elif level == 1 and text == 'Lời mở đầu':
                doc.add_paragraph(text, style='Front Heading')
            else:
                match = re.match(r'Chương (\d+)', text)
                app = re.match(r'Phụ lục ([A-Z])', text)
                if match and match[1] == '1':
                    p = doc.add_paragraph('Danh mục hình và bảng', style='Front Heading')
                    p.paragraph_format.page_break_before = True
                    p = doc.add_paragraph('Danh mục hình')
                    p.paragraph_format.first_line_indent = Cm(0)
                    font(p.runs[0], bold=True)
                    p = doc.add_paragraph()
                    p.paragraph_format.first_line_indent = Cm(0)
                    field(p, 'TOC \\t "Figure Caption,1" \\h \\z', 'Danh mục hình')
                    p = doc.add_paragraph('Danh mục bảng')
                    p.paragraph_format.first_line_indent = Cm(0)
                    font(p.runs[0], bold=True)
                    p = doc.add_paragraph()
                    p.paragraph_format.first_line_indent = Cm(0)
                    field(p, 'TOC \\t "Table Caption,1" \\h \\z', 'Danh mục bảng')
                    body = doc.add_section(WD_SECTION_START.NEW_PAGE)
                    page_system(body, 'decimal')
                    p = doc.add_heading(text, level)
                    p.paragraph_format.page_break_before = False
                else:
                    p = doc.add_heading(text, level)
                if level == 1:
                    chapter = match[1] if match else app[1] if app else None
                    references = text == 'Tài liệu tham khảo'
            i += 1
            continue
        if line.startswith('|'):
            rows = []
            while i < len(lines) and lines[i].strip().startswith('|'):
                parts = [c.strip() for c in lines[i].strip().strip('|').split('|')]
                if not all(re.fullmatch(r':?-+:?', c) for c in parts):
                    rows.append(parts)
                i += 1
            tables[chapter] = tables.get(chapter, 0) + 1
            table(doc, rows, chapter, tables[chapter])
            continue
        img = re.fullmatch(r'!\[(.+)\]\((.+)\)', line)
        if img:
            picture(doc, img[1], img[2])
        else:
            p = doc.add_paragraph(line)
            if references or line.startswith('Nguồn'):
                p.paragraph_format.first_line_indent = Cm(0)
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                if references:
                    p.paragraph_format.keep_together = True
                    p.paragraph_format.line_spacing = 1.15
                    p.paragraph_format.space_after = Pt(8)
        i += 1
    update = OxmlElement('w:updateFields')
    update.set(qn('w:val'), 'true')
    doc.settings.element.append(update)
    for st in doc.styles:
        for border in list(st.element.iter(qn('w:pBdr'))):
            border.getparent().remove(border)
    doc.core_properties.title = 'So sánh kiến trúc Point to Point và Hub and Spoke trong EAI'
    doc.core_properties.subject = 'Báo cáo tổng nhóm 16 học phần RIPT1305'
    doc.core_properties.author = 'Nguyễn Lê Anh; Nguyễn Quang Hoàng; Nguyễn Khánh Toàn'
    doc.core_properties.keywords = 'EAI, Point-to-Point, Hub-and-Spoke, RIPT1305, Nhóm 16'
    doc.save(OUTPUT)
    print(OUTPUT)
    print(f'Paragraphs: {len(doc.paragraphs)}; tables: {len(doc.tables)}; figures: {len(doc.inline_shapes)}')


if __name__ == '__main__':
    build()
