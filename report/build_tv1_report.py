"""Build the TV1 report draft. Authoring dependencies: python-docx and Pillow.

Run on Windows using an authoring environment with both packages installed and
Times New Roman available in C:/Windows/Fonts. These are not backend dependencies.
Word updates the TOC before the draft is rendered and visually checked.
"""
from pathlib import Path
import re
import json
import sys

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
FONT='Times New Roman'
doc=Document()
sec=doc.sections[0]
sec.page_width=Cm(21); sec.page_height=Cm(29.7)
sec.top_margin=Cm(2); sec.bottom_margin=Cm(2)
sec.left_margin=Cm(2.5); sec.right_margin=Cm(2)

def set_font(font,size=13,bold=None):
    font.name=FONT; font.size=Pt(size); font.color.rgb=RGBColor(0,0,0)
    if bold is not None:font.bold=bold

for style in doc.styles:
    if style.type in (1,2):
        set_font(style.font)
        rpr=style.element.get_or_add_rPr()
        rf=rpr.find(qn('w:rFonts'))
        if rf is None:rf=OxmlElement('w:rFonts');rpr.insert(0,rf)
        for key in ['ascii','hAnsi','eastAsia','cs']:rf.set(qn('w:'+key),FONT)
        for key in ['asciiTheme','hAnsiTheme','eastAsiaTheme','cstheme']:rf.attrib.pop(qn('w:'+key),None)

for name,size in [('Title',24),('Subtitle',14),('Heading 1',16),('Heading 2',14),('Heading 3',13)]:
    set_font(doc.styles[name].font,size,True)
    pf=doc.styles[name].paragraph_format
    pf.space_before=Pt(10);pf.space_after=Pt(6);pf.keep_with_next=True
normal=doc.styles['Normal'].paragraph_format
normal.line_spacing=1.3;normal.space_after=Pt(6);normal.widow_control=True
normal.first_line_indent=Cm(.75)
for name in ['List Bullet','List Number','Caption']:
    p=doc.styles[name].paragraph_format
    p.line_spacing=1.15;p.space_after=Pt(4);p.first_line_indent=Cm(0)
set_font(doc.styles['Caption'].font,13)
for name in ['TOC 1','TOC 2']:
    style=doc.styles[name] if name in doc.styles else doc.styles.add_style(name,WD_STYLE_TYPE.PARAGRAPH)
    set_font(style.font,13)
    style.paragraph_format.first_line_indent=Cm(0)
    style.paragraph_format.line_spacing=1
    style.paragraph_format.space_before=Pt(0);style.paragraph_format.space_after=Pt(1)
    style.paragraph_format.keep_with_next=False
    if name=='TOC 2':style.paragraph_format.left_indent=Cm(.5)
for style in doc.styles:
    for border in list(style.element.iter(qn('w:pBdr'))):border.getparent().remove(border)
    for auto in list(style.element.iter(qn('w:autoRedefine'))):auto.getparent().remove(auto)

def plain(text):
    text=re.sub(r'!\[([^]]*)\]\([^)]*\)',r'\1',text)
    text=re.sub(r'\[([^]]+)\]\([^)]*\)',r'\1',text)
    return text.replace('**','').replace('`','').replace('*','').replace('→',' → ')

def paragraph(text,style=None):
    p=doc.add_paragraph(style=style)
    p.add_run(plain(text))
    p.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY if style is None and max(map(len,text.split()),default=0)<35 else WD_ALIGN_PARAGRAPH.LEFT
    return p

def heading(text,level=1):
    # Keep author numbering, while using real Word heading levels for the TOC.
    p=doc.add_heading(plain(text),level)
    p.paragraph_format.first_line_indent=Cm(0)
    if level==1:p.paragraph_format.page_break_before=True
    return p

def field(paragraph,code):
    run=paragraph.add_run(); begin=OxmlElement('w:fldChar');begin.set(qn('w:fldCharType'),'begin');run._r.append(begin)
    instr=OxmlElement('w:instrText');instr.set(qn('xml:space'),'preserve');instr.text=' '+code+' ';run._r.append(instr)
    sep=OxmlElement('w:fldChar');sep.set(qn('w:fldCharType'),'separate');run._r.append(sep)
    end=OxmlElement('w:fldChar');end.set(qn('w:fldCharType'),'end');run._r.append(end)

def table(headers,rows,widths=None):
    t=doc.add_table(rows=1,cols=len(headers));t.alignment=WD_TABLE_ALIGNMENT.CENTER;t.autofit=False
    if widths is None and headers[0]=='Thành phần':widths=[3.1,1.4,5.7,6.3]
    if widths is None and headers[0]=='Tiêu chí':widths=[3.2,6.7,6.6]
    if widths is None:
        weights=[max(len(plain(str(row[i]))) for row in [headers,*rows]) for i in range(len(headers))]
        weights=[max(10,min(w,55)) for w in weights];widths=[16.5*w/sum(weights) for w in weights]
    for i,width in enumerate(widths):t.columns[i].width=Cm(width)
    for i,h in enumerate(headers):t.rows[0].cells[i].text=plain(str(h))
    for row in rows:
        cells=t.add_row().cells
        for i,val in enumerate(row):cells[i].text=plain(str(val))
    pr=t._tbl.tblPr
    borders=OxmlElement('w:tblBorders')
    for edge in ['top','left','bottom','right','insideH','insideV']:
        e=OxmlElement('w:'+edge);e.set(qn('w:val'),'single');e.set(qn('w:sz'),'4');e.set(qn('w:color'),'000000');borders.append(e)
    pr.append(borders)
    margins=OxmlElement('w:tblCellMar')
    for edge in ['top','left','bottom','right']:
        e=OxmlElement('w:'+edge);e.set(qn('w:w'),'90');e.set(qn('w:type'),'dxa');margins.append(e)
    pr.append(margins)
    for j,row in enumerate(t.rows):
        trpr=row._tr.get_or_add_trPr(); no_split=OxmlElement('w:cantSplit');trpr.append(no_split)
        if j==0:repeat=OxmlElement('w:tblHeader');trpr.append(repeat)
        for i,c in enumerate(row.cells):
            c.width=Cm(widths[i]);c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
            shd=OxmlElement('w:shd');shd.set(qn('w:val'),'clear');shd.set(qn('w:fill'),'FFFFFF');c._tc.get_or_add_tcPr().append(shd)
            cell_borders=OxmlElement('w:tcBorders')
            for edge in ['top','left','bottom','right']:
                b=OxmlElement('w:'+edge);b.set(qn('w:val'),'single');b.set(qn('w:sz'),'4');b.set(qn('w:color'),'000000');cell_borders.append(b)
            c._tc.get_or_add_tcPr().append(cell_borders)
            for p in c.paragraphs:
                pf=p.paragraph_format;pf.first_line_indent=Cm(0);pf.line_spacing=1.1;pf.space_after=Pt(2);pf.space_before=Pt(2)
                p.alignment=WD_ALIGN_PARAGRAPH.LEFT
                for r in p.runs:set_font(r.font,13,j==0)
    paragraph('')
    return t

def figure(path,caption):
    p=doc.add_paragraph();p.paragraph_format.first_line_indent=Cm(0);p.paragraph_format.keep_with_next=True
    p.add_run().add_picture(str(path),width=Cm(16.2));p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    p=doc.add_paragraph(caption,style='Caption');p.alignment=WD_ALIGN_PARAGRAPH.CENTER

def report_diagram(expanded):
    from PIL import Image,ImageDraw,ImageFont
    folder=HERE/'images';folder.mkdir(exist_ok=True)
    path=folder/('p2p_4app_report.png' if expanded else 'p2p_3app_report.png')
    im=Image.new('RGB',(1000,740),'white');draw=ImageDraw.Draw(im)
    regular=ImageFont.truetype('C:/Windows/Fonts/times.ttf',30)
    bold=ImageFont.truetype('C:/Windows/Fonts/timesbd.ttf',34)
    def node(box,lines):
        draw.rectangle(box,outline='black',width=2)
        for i,line in enumerate(lines):draw.text((box[0]+15,box[1]+15+i*40),line,font=bold if i==0 else regular,fill='black')
    def arrow(points):
        draw.line(points,fill='black',width=3)
        x,y=points[-1];draw.polygon([(x,y),(x-15,y-8),(x-15,y+8)],fill='black')
    draw.text((30,20),'P2P bốn ứng dụng' if expanded else 'P2P ba ứng dụng',font=bold,fill='black')
    node((30,100,420,225),['Caller kiểm thử','POST /registrations'])
    draw.line([(225,225),(225,310)],fill='black',width=3);draw.polygon([(225,310),(217,295),(233,295)],fill='black')
    node((30,310,420,485),['Academic :8001','Lưu đăng ký PENDING','Ánh xạ và gửi HTTP','DB Academic riêng'])
    targets=[(100,['LMS :8002','POST /enrollments','DB LMS riêng']),(310,['Finance :8003','POST /invoices','Tự tính học phí'])]
    if expanded:targets.append((520,['Notification :8004','POST /notify','Mock SIMULATED']))
    for i,(y,lines) in enumerate(targets):
        node((580,y,970,y+155),lines)
        start=345+i*55
        arrow([(420,start),(480+i*20,start),(480+i*20,y+77),(580,y+77)])
    draw.text((30,700),f'{3 if expanded else 2} quan hệ nội bộ. Không tính caller, GET và response.',font=regular,fill='black')
    im.save(path)
    return path

def markdown(path,stop_heading=None):
    lines=path.read_text(encoding='utf-8').splitlines();i=0
    while i<len(lines):
        s=lines[i].strip()
        if stop_heading and s.startswith(stop_heading):break
        if not s or s.startswith('>') or s.startswith('Chủ trì:') or s=='---':i+=1;continue
        if s.startswith('|'):
            block=[]
            while i<len(lines) and lines[i].lstrip().startswith('|'):
                parts=[x.strip() for x in lines[i].strip().strip('|').split('|')]
                if not all(re.fullmatch(r':?-+:?',x.replace(' ','')) for x in parts):block.append(parts)
                i+=1
            table(block[0],block[1:]);continue
        image=re.fullmatch(r'!\[([^]]+)\]\(([^)]+)\)',s)
        if image:
            doc.add_page_break()
            figure(report_diagram('4app' in image[2]),image[1]);i+=1;continue
        m=re.match(r'^(#{1,3})\s+(.+)',s)
        if m:
            # The reference list is collected once at the end.
            if m[2]=='Tài liệu tham khảo':break
            heading(m[2],min(len(m[1]),3));i+=1;continue
        if s.startswith('```'):
            i+=1
            while i<len(lines) and not lines[i].startswith('```'):
                p=paragraph(lines[i]);p.paragraph_format.first_line_indent=Cm(0);p.paragraph_format.line_spacing=1.05;i+=1
            i+=1;continue
        if re.match(r'^[-*]\s+',s):paragraph(s[2:],'List Bullet')
        elif re.match(r'^\d+\.\s+',s):paragraph(re.sub(r'^\d+\.\s+','',s),'List Number')
        else:paragraph(s)
        i+=1

# Cover follows the supplied university report reference. Logos remain unmodified.
for name,size in [('Cover Institution',14),('Cover Unit',13),('Cover Course',17),
                  ('Cover Topic',16),('Cover Label',13),('Cover Metadata',13),('Cover Date',13)]:
    style=doc.styles.add_style(name,WD_STYLE_TYPE.PARAGRAPH)
    style.base_style=doc.styles['Normal'];set_font(style.font,size,True)
    pf=style.paragraph_format
    pf.first_line_indent=Cm(0);pf.line_spacing=1;pf.space_before=Pt(0);pf.space_after=Pt(0)
    pf.keep_with_next=True

def cover_paragraph(text,style,before=0,after=0):
    p=doc.add_paragraph(text,style=style);p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.left_indent=Cm(-.25);p.paragraph_format.right_indent=Cm(.25)
    p.paragraph_format.space_before=Pt(before);p.paragraph_format.space_after=Pt(after)
    return p

sec.different_first_page_header_footer=True
# Place the frame isolated from TV1's reference behind the first page only.
hp=sec.first_page_header.paragraphs[0]
hp.paragraph_format.space_after=Pt(0);hp.paragraph_format.line_spacing=Pt(1)
inline=hp.add_run().add_picture(str(HERE/'assets/cover_frame_reference.png'),
                              width=sec.page_width,height=sec.page_height)._inline
anchor=OxmlElement('wp:anchor')
for key,value in [('distT','0'),('distB','0'),('distL','0'),('distR','0'),
                  ('simplePos','0'),('relativeHeight','0'),('behindDoc','1'),
                  ('locked','0'),('layoutInCell','1'),('allowOverlap','1')]:anchor.set(key,value)
simple=OxmlElement('wp:simplePos');simple.set('x','0');simple.set('y','0');anchor.append(simple)
for axis in ['H','V']:
    position=OxmlElement('wp:position'+axis);position.set('relativeFrom','page')
    offset=OxmlElement('wp:posOffset');offset.text='0';position.append(offset);anchor.append(position)
anchor.append(inline.find(qn('wp:extent')))
effect=OxmlElement('wp:effectExtent')
for side in ['l','t','r','b']:effect.set(side,'0')
anchor.append(effect);anchor.append(OxmlElement('wp:wrapNone'))
for tag in ['wp:docPr','wp:cNvGraphicFramePr','a:graphic']:
    child=inline.find(qn(tag))
    if child is not None:anchor.append(child)
anchor.find(qn('wp:docPr')).set('descr','Khung viền và bốn góc hoa lá theo ảnh mẫu bìa TV1 cung cấp')
inline.getparent().replace(inline,anchor)

cover_paragraph('HỌC VIỆN CÔNG NGHỆ BƯU CHÍNH VIỄN THÔNG','Cover Institution',24,7)
cover_paragraph('VIỆN KHOA HỌC KỸ THUẬT BƯU ĐIỆN','Cover Unit')
p=cover_paragraph('','Cover Label',76,82)
p.add_run().add_picture(str(HERE/'assets/ptit_logo.png'),height=Cm(3.6))
p.add_run('     ')
p.add_run().add_picture(str(HERE/'assets/ript_logo.png'),height=Cm(3.6))
p=cover_paragraph('BÁO CÁO BÀI TẬP LỚN','Title',0,12)
p.paragraph_format.first_line_indent=Cm(0);p.paragraph_format.line_spacing=1
cover_paragraph('NHẬP MÔN TÍCH HỢP HỆ THỐNG','Cover Course',0,18)
cover_paragraph('CHỦ ĐỀ 5','Cover Label',0,10)
cover_paragraph('SO SÁNH KIẾN TRÚC POINT-TO-POINT\nVÀ HUB-AND-SPOKE TRONG EAI','Cover Topic',0,52)
for label,value in [('Giảng viên hướng dẫn:','TS. Nguyễn Huy Trung'),
                    ('Lớp học phần:','RIPT1305-20261-02'),('Nhóm thực hiện:','16')]:
    p=doc.add_paragraph(style='Cover Metadata')
    pf=p.paragraph_format;pf.left_indent=Cm(2.7);pf.tab_stops.add_tab_stop(Cm(7.4));pf.space_after=Pt(10)
    p.add_run(label+'\t');r=p.add_run(value);r.bold=False
p=cover_paragraph('Hà Nội, tháng 12 năm 2026','Cover Date',78,0)
p.runs[0].italic=True;p.paragraph_format.keep_with_next=False

heading('LỜI MỞ ĐẦU')
paragraph('Một yêu cầu đăng ký học phần thường liên quan đến nhiều ứng dụng có trách nhiệm và dữ liệu khác nhau. Khi Academic ghi nhận đăng ký, LMS cần nhận thông tin ghi danh và Finance cần lập hóa đơn theo đơn giá riêng. Việc trao đổi đúng dữ liệu giữa các ứng dụng là điều kiện để luồng nghiệp vụ được thực hiện nhất quán trong phạm vi đã thiết kế.')
paragraph('Bài tập này so sánh hai cách tổ chức tích hợp: Academic gọi trực tiếp từng ứng dụng đích theo kiến trúc Point-to-Point và Academic gửi sự kiện chuẩn qua một Integration Hub. Nhóm dùng cùng nghiệp vụ, bộ dữ liệu giả lập và quy tắc tính học phí để đối chiếu số quan hệ tích hợp, vị trí ánh xạ dữ liệu, phạm vi thay đổi khi thêm Notification và tác động của lỗi dịch vụ.')
paragraph('Phần việc của sinh viên 1 gồm hợp đồng API, cấu hình và HTTP client dùng chung, Academic, hai client tích hợp, kiểm thử nhánh P2P, sơ đồ và nội dung lý thuyết. Bản bàn giao này trình bày đầy đủ chương 1–2 và phần triển khai P2P để ghép chương 4. Chương 3–6 và báo cáo cuối sẽ được bổ sung theo phân công của sinh viên 2 và sinh viên 3.')
paragraph('Các kết luận được giới hạn trong demo HTTP đồng bộ với một nguồn phát sự kiện. Việc kiểm chứng một môi trường không thay cho chạy chéo toàn nhóm; các kết quả chưa có bằng chứng được giữ ở trạng thái chờ. Tài liệu tham khảo được ghi rõ ở cuối báo cáo; dữ liệu và hướng dẫn tái lập được trình bày trong phụ lục.')

toc_heading=heading('MỤC LỤC')
toc_style=doc.styles.add_style('MucLucTitle',WD_STYLE_TYPE.PARAGRAPH)
set_font(toc_style.font,16,True)
toc_heading.style=toc_style
outline=OxmlElement('w:outlineLvl');outline.set(qn('w:val'),'9');toc_heading._p.get_or_add_pPr().append(outline)
toc=doc.add_paragraph();toc.paragraph_format.first_line_indent=Cm(0)
field(toc,'TOC \\o "1-2" \\h \\z \\u')

markdown(HERE/'chapters/01_bai_toan.md',stop_heading='## Liên kết bằng chứng')
markdown(HERE/'chapters/02_co_so_ly_thuyet.md')

heading('Chương 3 Thiết kế chung').paragraph_format.page_break_before=False
paragraph('Phần do sinh viên 2 chủ trì theo REP02, tiếp tục sử dụng bản thảo chapters/03_thiet_ke_chung.md. Nội dung và bảng thiết kế cuối sẽ được ghép sau khi chủ trì hoàn thiện và reviewer kiểm tra.')

heading('Chương 4 Triển khai hai kiến trúc và mở rộng')
heading('4.1 Phần triển khai P2P do sinh viên 1 bàn giao',2)
# Exclude historical progress banners and acceptance notes from the report body.
source=(HERE/'contributions/p2p_implementation.md').read_text(encoding='utf-8')
start=source.index('## Trình tự và quyền dữ liệu')
scratch=HERE/'.tv1_content.md';scratch.write_text(source[start:],encoding='utf-8')
try:markdown(scratch,stop_heading='## Sơ đồ và phạm vi thay đổi')
finally:scratch.unlink(missing_ok=True)
heading('4.2 Phần Hub và biểu đồ tuần tự chờ bàn giao',2)
paragraph('Sinh viên 2 hoàn thiện phần triển khai Hub và tổng hợp chương 4 theo REP02; sinh viên 3 cung cấp biểu đồ tuần tự theo REP03. Các phần này tiếp tục ở tệp chương tương ứng và chưa được xác nhận hoàn thành trong bản bàn giao TV1.')

heading('Chương 5 Kiểm thử và so sánh').paragraph_format.page_break_before=False
paragraph('Sinh viên 3 hoàn thiện chương 5 theo REP03. Đầu vào đã có gồm kết quả CMP01 qua bốn cấu hình tại connection_counts.md và evidence/cmp01_review_20261203/. FAILH và các ca TC-05/07 bốn ứng dụng tiếp tục chờ sinh viên 2. Không dùng ca Hub dừng ở baseline để thay kết quả bốn ứng dụng.')

heading('Chương 6 Kết luận và hướng cải tiến').paragraph_format.page_break_before=False
paragraph('Sinh viên 3 hoàn thiện kết luận chung, hạn chế và hướng cải tiến sau khi nhận đủ kết quả hai kiến trúc. Phần này chưa được viết thay cho người chủ trì. Demo hiện tại không có tự retry hoặc replay, rollback phân tán hay cấu hình Hub dự phòng.')

heading('TÀI LIỆU THAM KHẢO')
refs=[
 '[1] Nick Gallagher và Michael Goodwin. What is enterprise application integration? IBM Think. Cập nhật ngày 06/04/2026. https://www.ibm.com/think/topics/enterprise-application-integration. Truy cập ngày 04/12/2026.',
 '[2] Gregor Hohpe và Bobby Woolf. Message Translator. Enterprise Integration Patterns. https://www.enterpriseintegrationpatterns.com/patterns/messaging/MessageTranslator.html. Truy cập ngày 04/12/2026.',
 '[3] Gregor Hohpe và Bobby Woolf. Message Router. Enterprise Integration Patterns. https://www.enterpriseintegrationpatterns.com/patterns/messaging/MessageRouter.html. Truy cập ngày 04/12/2026.',
 '[4] Gregor Hohpe và Bobby Woolf. Message Broker. Enterprise Integration Patterns. https://www.enterpriseintegrationpatterns.com/patterns/messaging/MessageBroker.html. Truy cập ngày 04/12/2026.'
]
for ref in refs:
    p=paragraph(ref);p.paragraph_format.first_line_indent=Cm(0);p.alignment=WD_ALIGN_PARAGRAPH.LEFT

heading('PHỤ LỤC')
heading('Phụ lục A Dữ liệu và thông điệp minh họa',2)
paragraph('Dữ liệu hoàn toàn giả lập. Thông điệp dưới đây lấy từ data/examples/academic_event.json, dùng minh họa schema; không phải phản hồi của một lần kiểm thử mới.')
event=json.loads((ROOT/'data/examples/academic_event.json').read_text(encoding='utf-8'))
for line in json.dumps(event,ensure_ascii=False,indent=2).splitlines():
    p=paragraph(line);p.paragraph_format.first_line_indent=Cm(0);p.paragraph_format.line_spacing=1.05;p.paragraph_format.space_after=Pt(1)
heading('Phụ lục B Lệnh chạy và đối soát P2P',2)
paragraph('Từ thư mục dự án, dùng PowerShell và môi trường đã cài requirements. Các runner tạo cụm riêng và tự dừng/reset trong phạm vi của lượt chạy. Thay tên thư mục output để giữ nguyên bằng chứng cũ.')
for command in ['python -m venv .venv','.venv/Scripts/python.exe -m pip install -r requirements.txt',
                '.venv/Scripts/python.exe scripts/run_scenarios.py --profile p2p_3app',
                '.venv/Scripts/python.exe scripts/run_scenarios.py --profile p2p_4app',
                '.venv/Scripts/python.exe -m pytest -q']:
    p=paragraph(command);p.paragraph_format.first_line_indent=Cm(0);p.alignment=WD_ALIGN_PARAGRAPH.LEFT
heading('Phụ lục C Bằng chứng và phạm vi bàn giao',2)
table(['Phần kiểm tra','Kết quả đã có','Giới hạn'],[
 ['Suite local 04/12','280 test đạt, không lỗi hoặc bỏ qua','JUnit riêng, không cộng với các lượt cũ'],
 ['HTTP 04/12','7 ca đạt, gồm đủ bốn cấu hình','Một máy; không thay M05 toàn nhóm hoặc FAILH Hub4'],
 ['CMP01','P2P 2/3 và Hub 3/4 quan hệ','Không suy tốc độ hoặc kết quả mạng đủ cặp'],
 ['Gói cuối','Công cụ và thư mục chuẩn bị đã sẵn','Chờ PDF cuối, phần nhóm và M05/M06']],[4.3,6.0,6.2])
paragraph('Nguồn đối chiếu: evidence/deep_source_review_20261204/, evidence/cmp01_review_20261203/, docs/TV1_DEN_0812.md và docs/BAN_GIAO_CHO_TV2_TV3.md. ZIP chuẩn bị có manifest SHA-256; không kèm môi trường .venv hoặc DB runtime. Nhóm trưởng tự nộp sau khi hoàn tất các đầu vào của nhóm.')

# Page number is also Times New Roman 13. The cover intentionally has no number.
sec.different_first_page_header_footer=True
footer=sec.footer.paragraphs[0];footer.alignment=WD_ALIGN_PARAGRAPH.CENTER
footer.paragraph_format.first_line_indent=Cm(0);field(footer,'PAGE')
settings=doc.settings.element
update=OxmlElement('w:updateFields');update.set(qn('w:val'),'true');settings.append(update)

# Apply explicit black font to every authored run, including captions and fields.
for p in list(doc.paragraphs)+list(sec.footer.paragraphs):
    for run in p.runs:
        if p.style.name not in ['Title','Subtitle','Heading 1','Heading 2','Heading 3'] and not p.style.name.startswith('Cover '):set_font(run.font,13)
doc.core_properties.title='So sánh kiến trúc Point to Point và Hub and Spoke trong EAI'
doc.core_properties.subject='Nhóm 16 Chủ đề 5 Lớp RIPT1305-20261-02'
doc.core_properties.author='Nhóm 16'
output=HERE/'BAO_CAO_CHU_DE_5_TV1_DRAFT.docx'
doc.save(output)
print(output)
