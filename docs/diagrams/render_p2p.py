"""Render original TV1 diagrams as Mermaid/SVG/PNG from one model.

Authoring helper only: Python + Pillow, not a runtime backend dependency.
Run: python docs/diagrams/render_p2p.py
"""
from pathlib import Path
from html import escape
import math

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
W, H = 1280, 760
INK, BLUE, GRAY, GREEN, PURPLE = '#233548', '#285B88', '#687586', '#247D66', '#7455A2'


def font(size, bold=False):
    candidates = [Path('C:/Windows/Fonts/arialbd.ttf' if bold else 'C:/Windows/Fonts/arial.ttf'),
                  Path('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf' if bold else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')]
    for path in candidates:
        if path.exists():
            return ImageFont.truetype(str(path), size)
    raise RuntimeError('Install Arial/DejaVu Sans to render Vietnamese labels')


class Canvas:
    def __init__(self):
        self.image = Image.new('RGB', (W, H), 'white')
        self.draw = ImageDraw.Draw(self.image)
        self.svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
                    '<rect width="1280" height="760" fill="white"/>']

    def text(self, x, y, value, size=20, color=INK, bold=False):
        self.draw.text((x, y), value, font=font(size, bold), fill=color, anchor='lt')
        self.svg.append(f'<text x="{x}" y="{y+size*.82}" font-family="Arial,DejaVu Sans,sans-serif" font-size="{size}" font-weight="{700 if bold else 400}" fill="{color}">{escape(value)}</text>')

    def rect(self, box, fill, color, dashed=False):
        x, y, width, height = box
        self.draw.rounded_rectangle((x,y,x+width,y+height), radius=13, fill=fill, outline=color, width=2)
        dash = ' stroke-dasharray="8 5"' if dashed else ''
        self.svg.append(f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="13" fill="{fill}" stroke="{color}" stroke-width="2"{dash}/>')
        if dashed:
            # Match SVG proposal/pending outlines with a lighter dashed inner rule.
            for a in range(x+14,x+width-14,14):
                self.draw.line((a,y,a+7,y),fill='white',width=2)
                self.draw.line((a,y+height,a+7,y+height),fill='white',width=2)

    def arrow(self, points, color=BLUE, dashed=False):
        flat = [(int(x),int(y)) for x,y in points]
        if dashed:
            for (x1,y1),(x2,y2) in zip(flat,flat[1:]):
                length=math.hypot(x2-x1,y2-y1)
                for start in range(0,int(length),16):
                    stop=min(start+9,length)
                    self.draw.line((x1+(x2-x1)*start/length,y1+(y2-y1)*start/length,
                                    x1+(x2-x1)*stop/length,y1+(y2-y1)*stop/length),fill=color,width=3)
        else:
            self.draw.line(flat,fill=color,width=3,joint='curve')
        (x0,y0),(x,y)=points[-2:]
        angle=math.atan2(y-y0,x-x0)
        head=[(x,y),(x-14*math.cos(angle-.45),y-14*math.sin(angle-.45)),(x-14*math.cos(angle+.45),y-14*math.sin(angle+.45))]
        self.draw.polygon(head,fill=color)
        coords=' '.join(f'{x},{y}' for x,y in points)
        dash=' stroke-dasharray="9 7"' if dashed else ''
        self.svg.append(f'<polyline points="{coords}" fill="none" stroke="{color}" stroke-width="3" stroke-linejoin="round"{dash}/>')
        self.svg.append(f'<polygon points="{" ".join(f"{x},{y}" for x,y in head)}" fill="{color}"/>')

    def node(self, box, lines, color=BLUE, fill='#EFF5FB', pending=False):
        self.rect(box,fill,color,pending)
        x,y,_,_=box
        for i,line in enumerate(lines):
            self.text(x+19,y+19+32*i,line,22 if i==0 else 19,color if i==0 else INK,i==0)

    def save(self, name):
        self.image.save(HERE/f'{name}.png')
        (HERE/f'{name}.svg').write_text('\n'.join(self.svg+['</svg>'])+'\n',encoding='utf-8')


def render(expanded=False):
    canvas=Canvas()
    title='P2P · Bốn ứng dụng — thiết kế mở rộng' if expanded else 'P2P · Baseline ba ứng dụng — đối chiếu code'
    subtitle='Dự kiến sau E2EP/EXTP; chưa có adapter Notification hoặc bằng chứng TC-03.' if expanded else 'Academic/LMS đã có code; Finance chờ FIN01. Chưa nghiệm thu baseline SUCCESS.'
    canvas.text(64,35,title,32,BLUE,True)
    canvas.text(64,85,subtitle,20,GRAY)
    canvas.node((65,170,350,88),['Caller kiểm thử','POST /registrations'],GRAY,'#F7F9FB')
    canvas.arrow([(240,258),(240,325)],GRAY)
    canvas.text(260,282,'Yêu cầu đăng ký',17,GRAY)
    canvas.node((65,325,350,190),['Academic · :8001','Validate → UUID → PENDING','p2p_client ánh xạ từng đích','SQLite Academic riêng'])
    targets=[('L','LMS · :8002','POST /enrollments','DB riêng · đã có code',145 if expanded else 180,GREEN,'#EDF8F3',False),
             ('F','Finance · :8003','POST /invoices','DB riêng · chờ FIN01',330 if expanded else 410,GRAY,'#F3F5F7',True)]
    if expanded:
        targets.append(('N','Notification · :8004','POST /notify (mock)','Thiết kế · chờ NOT01/EXTP',515,PURPLE,'#F5F1FB',True))
    mmd=['flowchart LR', '    C["Caller kiểm thử<br/>POST /registrations"]',
         '    A["Academic :8001<br/>Validate → UUID → PENDING<br/>Adapter P2P; SQLite riêng"]', '    C --> A']
    for index,(key,title,endpoint,note,y,color,fill,pending) in enumerate(targets):
        source_y=(380,425,470)[index]
        end_y=y+62
        canvas.arrow([(415,source_y),(650,source_y),(650,end_y),(820,end_y)],color,key=='N')
        canvas.text(665,end_y-30,endpoint.replace(' (mock)',''),17,color)
        canvas.node((820,y,350,125),[title,endpoint,note],color,fill,pending)
        mmd.append(f'    {key}["{title}<br/>{endpoint}<br/>{note}"]')
        mmd.append(f'    A {"-.->" if key=="N" else "-->"}|"{endpoint}"| {key}')
    canvas.rect((65,665,1105,69),'#F7F9FB','#DCE4EC')
    canvas.text(84,677,f'Quan hệ chuyển tiếp nội bộ: {3 if expanded else 2}. Mỗi đích giữ DB và nghiệp vụ riêng.',18,INK,True)
    canvas.text(84,707,'Không cộng caller, health/GET quan sát hoặc HTTP response vào số quan hệ này.',17,GRAY)
    mmd += ['    classDef ready fill:#EDF8F3,stroke:#247D66,color:#233548;',
            '    classDef pending fill:#F3F5F7,stroke:#687586,stroke-dasharray:5 4,color:#233548;',
            '    classDef planned fill:#F5F1FB,stroke:#7455A2,stroke-dasharray:5 4,color:#233548;',
            '    class L ready;', '    class F pending;']
    if expanded: mmd.append('    class N planned;')
    name='arch_p2p_4app_design' if expanded else 'arch_p2p_3app'
    canvas.save(name)
    (HERE/f'{name}.mmd').write_text('\n'.join(mmd)+'\n',encoding='utf-8')


def render_verified(expanded=False):
    """New figures for executed TV1 cases; preserve original proposal figures."""
    canvas = Canvas()
    canvas.text(64, 35, 'P2P · Bốn ứng dụng — EXTP' if expanded else 'P2P · Ba ứng dụng — E2EP', 32, BLUE, True)
    canvas.text(64, 85, 'Đã chạy kiểm tra kỹ thuật; chờ reviewer xác nhận. Mỗi ứng dụng có DB riêng.', 20, GRAY)
    canvas.node((65, 170, 350, 88), ['Caller kiểm thử', 'POST /registrations'], GRAY, '#F7F9FB')
    canvas.arrow([(240, 258), (240, 325)], GRAY)
    canvas.node((65, 325, 350, 190), ['Academic · :8001', 'Validate → UUID → PENDING', 'p2p_client ánh xạ từng đích', 'SQLite Academic riêng'])
    targets = [('L', 'LMS · :8002', 'POST /enrollments', 'Ghi danh ENROLLED', 145 if expanded else 180),
               ('F', 'Finance · :8003', 'POST /invoices', 'Finance tự tính học phí', 330 if expanded else 410)]
    if expanded:
        targets.append(('N', 'Notification · :8004', 'POST /notify', 'Mock · SIMULATED', 515))
    mmd = ['flowchart LR', '    C["Caller"] --> A["Academic :8001<br/>DB riêng; adapter P2P"]']
    for index, (key, title, endpoint, note, y) in enumerate(targets):
        source_y, end_y = (380, 425, 470)[index], y + 62
        color, fill = (PURPLE, '#F5F1FB') if key == 'N' else (GREEN, '#EDF8F3')
        canvas.arrow([(415, source_y), (650, source_y), (650, end_y), (820, end_y)], color)
        canvas.text(665, end_y - 30, endpoint, 17, color)
        canvas.node((820, y, 350, 125), [title, endpoint, note], color, fill)
        mmd += [f'    {key}["{title}<br/>{note}<br/>DB riêng"]', f'    A -->|"{endpoint}"| {key}']
    canvas.rect((65, 665, 1105, 69), '#F7F9FB', '#DCE4EC')
    canvas.text(84, 677, f'Quan hệ chuyển tiếp nội bộ: {3 if expanded else 2}. Health, GET, caller và response không tính thêm.', 18, INK, True)
    canvas.text(84, 707, 'Finance lỗi: không rollback; thông báo chỉ xác nhận đã ghi nhận yêu cầu, không xác nhận thanh toán.', 17, GRAY)
    name = 'arch_p2p_4app_verified' if expanded else 'arch_p2p_3app_verified'
    canvas.save(name)
    (HERE / f'{name}.mmd').write_text('\n'.join(mmd) + '\n', encoding='utf-8')


if __name__=='__main__':
    render_verified()
    render_verified(expanded=True)
    print('Rendered verified P2P figures; preserved original design figures.')
