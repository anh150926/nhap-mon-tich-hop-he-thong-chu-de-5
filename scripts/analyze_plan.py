"""Summarize task dependencies, readiness and progress from the current plan.

Standard library only. Reads the synchronized CSV, writes JSON/Markdown analysis;
never changes task status, target dates, source CSV, workbook or Git state.
"""
from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
from datetime import date, timedelta
import json
from pathlib import Path

MEMBERS = ('TV1', 'TV2', 'TV3')
STEP = 0.25


def ids(value):
    return [part.strip() for part in value.split(',') if part.strip() and part.strip() != '—']


def read_tasks(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        source = list(csv.DictReader(stream))
    tasks = []
    for row in source:
        tasks.append(dict(
            id=row['Mã việc'], title=row['Công việc'], owner=row['Phụ trách'],
            reviewer=row['Kiểm tra chéo'], priority=row['Ưu tiên'], status=row['Trạng thái'],
            start=row['BĐ mục tiêu'], due=row['HT mục tiêu'],
            start_deps=ids(row['Chờ để bắt đầu']), finish_deps=ids(row['Chờ để nghiệm thu']),
            parallel_with=row['Có thể song song'], priority_reason=row['Lý do ưu tiên'],
            on_delay=row['Nếu bị trễ'],
        ))
        # Retain compatibility with historical CSV snapshots and scheduler tests.
        # The current plan has no effort estimates; do not invent missing hours.
        if 'Giờ chủ trì' in row:
            tasks[-1].update(hours=float(row['Giờ chủ trì']),
                             review_hours=float(row['Giờ review']),
                             prep_hours=float(row['Giờ chuẩn bị']))
    validate_tasks(tasks)
    return tasks


def validate_tasks(tasks):
    lookup = {t['id']: t for t in tasks}
    if len(lookup) != len(tasks):
        raise ValueError('Trùng mã việc')
    active, visited = set(), set()

    def visit(key):
        if key in active:
            raise ValueError('Phụ thuộc vòng: ' + key)
        if key in visited:
            return
        active.add(key)
        t = lookup[key]
        if t['owner'] not in (*MEMBERS, 'ALL') or t['priority'] not in ('P0', 'P1', 'P2'):
            raise ValueError('Chủ trì/ưu tiên không hợp lệ: ' + key)
        if t['owner'] != 'ALL' and (t['reviewer'] not in MEMBERS or t['reviewer'] == t['owner']):
            raise ValueError('Review chéo không hợp lệ: ' + key)
        if 'hours' in t and (not 0 <= t['prep_hours'] <= t['hours'] or t['review_hours'] < 0):
            raise ValueError('Giờ không hợp lệ: ' + key)
        for dep in t['start_deps'] + t['finish_deps']:
            if dep not in lookup:
                raise ValueError(f'Thiếu phụ thuộc: {key}/{dep}')
            if t['priority'] != 'P2' and lookup[dep]['priority'] == 'P2':
                raise ValueError('Việc cơ sở phụ thuộc tùy chọn: ' + key)
            visit(dep)
        active.remove(key)
        visited.add(key)

    for key in lookup:
        visit(key)


@dataclass
class Activity:
    key: str
    task: str
    part: str
    units: int
    resources: tuple
    deps: tuple
    priority: int
    due: str


def schedule(tasks, start_date, daily_hours=4, adjustments=None, handoff_lags_days=None):
    """List schedule, 15-minute working slots, explicit reviews.

    Targets are soft due dates, not release constraints. An owner may prepare
    only prep_hours before acceptance dependencies finish. Final work and review
    wait for all required real inputs. No parallel work by the same person.
    """
    adjustments = adjustments or {}
    handoff_lags_days = handoff_lags_days or {}
    core = [t for t in tasks if t['priority'] != 'P2']
    lookup = {t['id']: t for t in core}
    if (set(adjustments) | set(handoff_lags_days)) - lookup.keys():
        raise ValueError('Điều chỉnh chứa mã không thuộc phạm vi cơ sở')
    daily_units = round(daily_hours / STEP)
    if daily_hours <= 0 or abs(daily_units * STEP - daily_hours) > 1e-8:
        raise ValueError('Giờ/ngày phải dương và là bội số 0,25')
    activities = {}

    def units(hours):
        result = round(hours / STEP)
        if hours < 0 or abs(result * STEP - hours) > 1e-8:
            raise ValueError('Giờ phải không âm và là bội số 0,25')
        return result

    for t in core:
        key = t['id']
        total = t['hours'] + adjustments.get(key, 0)
        if total < 0:
            raise ValueError('Điều chỉnh làm giờ âm: ' + key)
        if t['status'] == 'Bỏ qua':
            raise ValueError('Phải rà lại phạm vi/phụ thuộc khi bỏ việc cơ sở: ' + key)
        done = t['status'] == 'Hoàn thành'
        total = 0 if done else total
        prep = min(t['prep_hours'], total) if t['finish_deps'] else total
        people = MEMBERS if t['owner'] == 'ALL' else (t['owner'],)
        priority = int(t['priority'][1])
        if t['owner']=='ALL' and key not in ('M01','M06'):
            # Independent checklist/cross-install work; no artificial joint meeting.
            parallel_nodes=[]
            for person in MEMBERS:
                node=key+':member:'+person
                activities[node]=Activity(node,key,'checklist',units(total),(person,),
                    tuple(d+':review' for d in t['start_deps']+t['finish_deps']),priority,t['due'])
                parallel_nodes.append(node)
            activities[key+':prepare']=Activity(key+':prepare',key,'prepare',0,(),tuple(parallel_nodes),priority,t['due'])
            activities[key+':finish']=Activity(key+':finish',key,'finish',0,(),(key+':prepare',),priority,t['due'])
            activities[key+':review']=Activity(key+':review',key,'review',0,(),(key+':finish',),priority,t['due'])
            continue
        for part, amount, deps, resources in [
            ('prepare', prep, tuple(d + ':review' for d in t['start_deps']), people),
            ('finish', total-prep,
             (key+':prepare',) + tuple(d+':review' for d in t['finish_deps']), people),
            ('review', 0 if done else t['review_hours'], (key+':finish',),
             () if t['owner'] == 'ALL' else (t['reviewer'],)),
        ]:
            node = key + ':' + part
            activities[node] = Activity(node, key, part, units(amount), tuple(resources), deps, priority, t['due'])

    pending = set(activities)
    completed, reserved, work_slots = {}, {p: {} for p in MEMBERS}, {}
    while pending:
        ready = [activities[key] for key in pending if all(d in completed for d in activities[key].deps)]
        if not ready:
            raise ValueError('Không thể lập lịch: phụ thuộc vòng hoặc đầu vào thiếu')
        # Urgent enablers first; target dates and stable key order break ties.
        ready.sort(key=lambda n: (n.priority, n.due, n.key))
        node = ready[0]
        earliest = max((completed[d][1] for d in node.deps), default=0)
        if node.part=='review' and lookup[node.task]['status']!='Hoàn thành':
            lag=handoff_lags_days.get(node.task,0)
            if lag<0 or round(lag*daily_units)!=lag*daily_units:
                raise ValueError('Số ngày chờ phải không âm và khớp ô thời gian')
            earliest+=round(lag*daily_units)
        begin = earliest
        if len(node.resources) == 1 and node.part != 'review' and node.units:
            # Owner work may pause for a scheduled review/meeting, then resume.
            chosen=[]
            cursor=earliest
            while len(chosen)<node.units:
                if cursor not in reserved[node.resources[0]]:
                    chosen.append(cursor)
                cursor+=1
            begin,finish=chosen[0],chosen[-1]+1
        else:
            while any(any(i in reserved[p] for i in range(begin, begin+node.units)) for p in node.resources):
                begin += 1
            finish = begin + node.units
            chosen=list(range(begin,finish))
        for person in node.resources:
            for tick in chosen:
                reserved[person][tick] = node.key
        completed[node.key] = (begin, finish)
        work_slots[node.key]=chosen
        pending.remove(node.key)

    def day_for(tick, finish=False):
        index = max(0, tick-1) if finish else tick
        return (start_date + timedelta(days=index // daily_units)).isoformat()

    table = []
    for t in core:
        key = t['id']
        starts = [completed[n.key][0] for n in activities.values() if n.task==key and n.units]
        begin = min(starts) if starts else completed[key+':review'][0]
        end = completed[key+':review'][1]
        target_day = date.fromisoformat(t['due'])
        due_units = ((target_day-start_date).days+1)*daily_units
        # Margin to this task's own target, NOT CPM total float or project slack.
        margin = (due_units-end)*STEP
        table.append(dict(id=key, owner=t['owner'], reviewer=t['reviewer'],
                          start=day_for(begin), finish=day_for(end, True),
                          start_slot=begin, finish_slot=end,
                          target=t['due'], margin_to_own_target_hours=round(margin, 2),
                          delta_calendar_days=(date.fromisoformat(day_for(end, True))-target_day).days))
    loads = []
    max_tick = max((end for _, end in completed.values()), default=0)
    for day_index in range((max_tick+daily_units-1)//daily_units):
        for person in MEMBERS:
            count = sum(tick in reserved[person] for tick in range(day_index*daily_units, (day_index+1)*daily_units))
            loads.append(dict(date=(start_date+timedelta(days=day_index)).isoformat(), member=person, hours=count*STEP))
            assert count <= daily_units
    for node in activities.values():
        assert all(completed[d][1] <= completed[node.key][0] for d in node.deps)
    return dict(tasks=table, daily_load=loads, activities=[dict(key=k, resources=list(activities[k].resources),
                hours=activities[k].units*STEP, start_slot=v[0], finish_slot=v[1], work_slots=work_slots[k]) for k,v in completed.items()],
                finish_slot=max_tick, finish=day_for(max_tick, True), daily_hours=daily_hours)


def analyze(tasks, start_date, daily_hours=4):
    baseline = schedule(tasks, start_date, daily_hours)
    base_rows = {t['id']: t for t in baseline['tasks']}
    cases = [
        ('Hoàn thành Notification sớm hơn 0,5 giờ', {'NOT01': -0.5}, {}),
        ('Hub Core tăng 2 giờ công', {'HUB01': 2}, {}),
        ('Finance tăng 1 giờ công', {'FIN01': 1}, {}),
        ('Fixture E2E tăng 1 giờ công', {'E2E00': 1}, {}),
        ('Contract tăng 1 giờ công', {'API01': 1}, {}),
        ('Hub bàn giao chậm thêm 1 ngày', {}, {'HUB01': 1}),
    ]
    scenarios = []
    for label, changes, waits in cases:
        result = schedule(tasks, start_date, daily_hours, changes, waits)
        rows = {t['id']: t for t in result['tasks']}
        scenarios.append(dict(label=label, adjustments=changes, handoff_lags_days=waits, finish=result['finish'],
            project_delta_work_hours=round((result['finish_slot']-baseline['finish_slot'])*STEP, 2),
            changed_tasks=[dict(id=k, baseline=base_rows[k]['finish'], forecast=v['finish'],
                               delta_work_hours=(v['finish_slot']-base_rows[k]['finish_slot'])*STEP)
                           for k,v in rows.items() if v['finish_slot'] != base_rows[k]['finish_slot']],
            milestone_finishes={k:rows[k]['finish'] for k in ('M03','M04','M05','M06','SUB01')}))
    return dict(assumptions=dict(start_date=start_date.isoformat(), hours_per_person_per_day=daily_hours,
        work_slot_hours=STEP, calendar='Mọi ngày lịch trong giai đoạn; chưa trừ lịch học/nghỉ riêng',
        status='Giả định khối lượng chưa nghiệm thu còn nguyên; không phải kết quả thực tế',
        method='Heuristic list scheduling; phần việc cá nhân được ngắt để review/họp; không phải nghiệm tối ưu/CPM'),
        baseline=baseline, scenarios=scenarios,
        capacity_checks=[dict(daily_hours=h,finish=(baseline if h==daily_hours else schedule(tasks,start_date,h))['finish']) for h in (3.5,4.0)])


def write_report(result, tasks, out_dir):
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir/'SCHEDULE_ANALYSIS.json').write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    lookup={t['id']:t for t in tasks}
    def table(headers, rows):
        clean=lambda value:str(value).replace('|',r'\|').replace('\n','<br>')
        return '| '+' | '.join(headers)+' |\n| '+' | '.join('---' for _ in headers)+' |\n'+'\n'.join('| '+' | '.join(clean(x) for x in r)+' |' for r in rows)
    lines=['# Phân tích lịch, song song và tình huống thay đổi', '',
        '**Đây là mô phỏng giả định, không phải kết quả triển khai hoặc ngày cam kết mới.**', '',
        f"Mốc tính từ {result['assumptions']['start_date']}; giả định mỗi người có {result['assumptions']['hours_per_person_per_day']:g} giờ/ngày, kể cả thời gian review và họp. Chia ô 15 phút, tính cả cuối tuần; phải sửa giả định theo lịch học thực tế.", '',
        'Ngày mục tiêu không khóa ngày bắt đầu. FS đủ thì được kéo việc lên sớm; nghiệm thu vẫn phải đủ đầu vào thật. Giờ chuẩn bị chỉ là phần được phép làm trước các đầu vào nghiệm thu; phần còn lại và review phải chờ đủ.', '',
        'Bộ xếp lịch dùng quy tắc ưu tiên P0 rồi P1, ngày mục tiêu và mã việc để phá hòa; tính giới hạn người và review. Việc cá nhân được ngắt để review/họp rồi tiếp tục; M01/M06 họp chung liền mạch. M02/M03/M04/M05 là checklist từng người có thể làm ở thời điểm khác nhau, mốc chỉ xong khi cả ba hoàn tất. Kết quả là một lịch khả thi theo giả định, không chứng minh lịch tối ưu hay đường găng CPM. Thay quy tắc có thể cho lịch khác.', '',
        'Dư địa dưới đây chỉ so với ngày mục tiêu của chính công việc, không phải độ dự trữ toàn mạng. Ngày cũ ADM01 đã qua nên có số âm; phải xác minh thực tế, không tự sửa lịch sử.', '',
        '## Kiểm tra giả định khả dụng', '',
        table(['Giờ/người/ngày','HT cơ sở theo lịch heuristic'],[[x['daily_hours'],x['finish']] for x in result['capacity_checks']]), '',
        'Nếu lịch heuristic vượt mốc nội bộ, cần rà lại khả dụng, thứ tự thực hiện và phần hỗ trợ có thể tinh gọn. Kết quả này không chứng minh bài toán không có lịch tốt hơn; không tự dời hạn hoặc cắt yêu cầu đề.', '',
        '## Dự báo cơ sở', '',
        table(['Mã','Chủ trì','Review','BĐ dự báo','HT dự báo','HT mục tiêu','Dư địa tới mục tiêu (giờ công)'],
              [[r['id'],r['owner'],r['reviewer'],r['start'],r['finish'],r['target'],r['margin_to_own_target_hours']] for r in result['baseline']['tasks']]), '',
        '## Tải từng ngày', '',
        table(['Ngày','Thành viên','Giờ chủ trì + review + họp'], [[r['date'],r['member'],r['hours']] for r in result['baseline']['daily_load']]), '',
        '## Kịch bản hoàn thành sớm hoặc tăng công sức', '',
        'Các ca đổi một ước lượng hoặc thời gian chờ bàn giao rồi xếp lại theo cùng quy tắc. Tăng 2 giờ công khác với bàn giao chậm 1 ngày; ca chờ bàn giao không cộng thêm giờ lao động, nhưng có thể đẩy việc phụ thuộc. Thay đổi ngày nộp còn phụ thuộc các nhánh và người thực hiện.', '',
        table(['Giả định','HT toàn bộ cơ sở','Chênh giờ công trên trục lịch','M03 / M04 / M05 / M06'],
              [[s['label'],s['finish'],s['project_delta_work_hours'],' / '.join(s['milestone_finishes'][m] for m in ('M03','M04','M05','M06'))] for s in result['scenarios']]), '',
        'Chênh trên trục lịch dùng cửa sổ làm việc giả định của nhóm; không phải số giờ công tăng của cả nhóm. Số âm nghĩa lịch heuristic mới kết thúc sớm hơn. Không suy ra công việc trễ bất kỳ đều làm toàn dự án trễ tương ứng.', '',
        '## Quy tắc cập nhật', '',
        '1. Hoàn thành sớm: giữ ngày mục tiêu để đối chiếu, điền ngày thực tế và bằng chứng, reviewer xác nhận rồi mới đánh dấu Hoàn thành. Bàn giao đầu vào ngay; người nhận chỉ kéo việc lên khi có thời gian trống.',
        '2. Có nguy cơ trễ: báo trong ngày cùng phần còn lại/việc bị chặn; cập nhật dự báo trong Ghi chú, xem các quan hệ FS và đầu vào nghiệm thu. Không dời mọi đầu việc theo cùng số ngày.',
        '3. Trong khi chờ: làm gói độc lập hoặc phần chuẩn bị đã ghi; dùng stub chỉ cho phát triển/unit test, không dùng làm bằng chứng tích hợp thật.',
        '4. Nếu một việc đang chặn ca nghiệm thu hoặc sắp tiêu hết dư địa, tạm nâng P1 lên P0; người rảnh hỗ trợ review/test hoặc nhận một phần được bàn giao rõ. Một tệp vẫn có một người chịu trách nhiệm.',
        '5. Không chạy hai công việc cần cùng một người trong cùng thời gian. Các ca lỗi chỉ song song khi có cụm/cổng/DB riêng; trên một cụm thì chạy lần lượt.',
        '6. Cắt OPT01 trước nếu có nguy cơ chậm. Không cắt hai kiến trúc, mở rộng, lỗi Hub, bằng chứng hoặc bước chạy bản giải nén. Không tự dời hạn giảng viên.', '',
        '## Chạy lại mô phỏng', '',
        'Sau khi đồng bộ thay đổi từ Excel sang CSV, chạy tại thư mục dự án:', '',
        '```powershell', 'python scripts/analyze_plan.py',
        'python scripts/analyze_plan.py --daily-hours 3.5',
        'python scripts/analyze_plan.py --adjust HUB01=2 --output-dir plan/scenarios/hub_plus_2h',
        'python scripts/analyze_plan.py --wait HUB01=1 --output-dir plan/scenarios/hub_wait_1day', '```', '',
        'Script chỉ đọc CSV và ghi báo cáo JSON/Markdown ở thư mục chỉ định; không đổi Excel, target, trạng thái, commit hoặc push. Sheet điều phối trong Excel là ảnh chụp phân tích tại lần phát hành tài liệu; nếu đổi đầu vào phải chạy lại báo cáo, không coi snapshot cũ là dự báo mới.', '',
        'Giá trị --adjust là số giờ tăng/giảm để thử giả định, không tự ghi thành giờ thực tế. Giờ chủ trì/review được giữ làm ước lượng nền; nếu có tiến độ thực tế một phần, người phụ trách phải ước lượng phần còn lại trước khi dùng kết quả làm dự báo.', '']
    if 'custom_scenario' in result:
        custom=result['custom_scenario']
        lines+=['## Kịch bản tùy chỉnh từ lệnh chạy', '',
            f"Điều chỉnh giờ: {custom['adjustments']}; chờ bàn giao: {custom.get('handoff_lags_days',{})}. Hoàn thành cơ sở dự báo: {custom['finish']}.", '',
            table(['Mã','BĐ dự báo','HT dự báo'],[[r['id'],r['start'],r['finish']] for r in custom['tasks']]), '']
    (out_dir/'SCHEDULE_ANALYSIS.md').write_text('\n'.join(lines), encoding='utf-8')


def write_progress_report(tasks, out_dir, as_of):
    """Report existing targets and real status without estimating work duration."""
    lookup={task['id']:task for task in tasks}
    records=[]
    for task in tasks:
        missing_start=[key for key in task['start_deps'] if lookup[key]['status']!='Hoàn thành']
        missing_finish=[key for key in task['finish_deps'] if lookup[key]['status']!='Hoàn thành']
        records.append({**task, 'waiting_to_start':missing_start,
                        'waiting_to_accept':list(dict.fromkeys(missing_start+missing_finish)),
                        'start_ready':not missing_start,
                        'acceptance_ready':not (missing_start or missing_finish),
                        'overdue':task['priority']!='P2' and task['status'] not in ('Hoàn thành','Bỏ qua')
                                  and date.fromisoformat(task['due'])<as_of})
    members=[]
    for member in MEMBERS:
        owned=[task for task in records if task['owner']==member and task['priority']!='P2']
        members.append(dict(member=member,owned=len(owned),
                            completed=sum(task['status']=='Hoàn thành' for task in owned),
                            overdue=sum(task['overdue'] for task in owned)))
    result=dict(as_of=as_of.isoformat(),tracking='tasks_deliverables_status_and_target_dates',
                total_tasks=len(tasks),completed=sum(t['status']=='Hoàn thành' for t in tasks),
                members=members,tasks=records)
    out_dir.mkdir(parents=True,exist_ok=True)
    (out_dir/'SCHEDULE_ANALYSIS.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    def table(headers,rows):
        return '\n'.join('| '+' | '.join(str(v) for v in row)+' |' for row in [headers,['---']*len(headers),*rows])
    lines=['# Phân tích phụ thuộc và tiến độ','',f"Ngày rà soát: {as_of.isoformat()}. Nguồn: IMPLEMENTATION_PLAN.csv.",'',
           'Theo dõi theo nhiệm vụ, người phụ trách, sản phẩm và ngày mục tiêu. Điều kiện đủ đầu vào không thay cho việc thực hiện, kiểm thử và review của chính đầu việc.','',
           table(['Thành viên','Việc cá nhân cơ sở','Đã hoàn thành','Quá hạn'],
                 [[m['member'],m['owned'],m['completed'],m['overdue']] for m in members]),'',
           f"Tổng {len(tasks)} việc; {result['completed']} Hoàn thành, gồm cả việc cá nhân và mốc chung.",'',
           table(['Mã','Chủ trì','Review','Ưu tiên','Trạng thái','BĐ mục tiêu','HT mục tiêu','Chờ bắt đầu','Chờ nghiệm thu'],
                 [[t['id'],t['owner'],t['reviewer'],t['priority'],t['status'],t['start'],t['due'],
                   ', '.join(t['waiting_to_start']) or '—',', '.join(t['waiting_to_accept']) or '—'] for t in records]),'',
           'Việc chưa đủ đầu vào nghiệm thu có thể chuẩn bị phần độc lập. Chỉ chốt kết quả sau khi đủ sản phẩm và bằng chứng; các nhánh độc lập tiếp tục theo phân công.','',
           'Cập nhật: `python scripts/analyze_plan.py`. Dùng `--as-of YYYY-MM-DD` khi cần giữ một ngày rà soát cố định. Script không sửa kế hoạch, trạng thái, workbook hoặc Git.','']
    (out_dir/'SCHEDULE_ANALYSIS.md').write_text('\n'.join(lines),encoding='utf-8')
    return result


def main():
    root=Path(__file__).resolve().parents[1]
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--csv',type=Path,default=root/'plan/IMPLEMENTATION_PLAN.csv')
    parser.add_argument('--tasks-json',type=Path,help=argparse.SUPPRESS)
    parser.add_argument('--start-date',default='2026-11-29')
    parser.add_argument('--as-of',default=date.today().isoformat())
    parser.add_argument('--daily-hours',type=float,default=4)
    parser.add_argument('--output-dir',type=Path,default=root/'plan')
    parser.add_argument('--adjust',action='append',default=[])
    parser.add_argument('--wait',action='append',default=[],help='Chờ thêm trước review/bàn giao, ví dụ HUB01=1 ngày')
    args=parser.parse_args()
    tasks=json.loads(args.tasks_json.read_text(encoding='utf-8')) if args.tasks_json else read_tasks(args.csv)
    validate_tasks(tasks)
    if not all('hours' in task for task in tasks):
        if args.adjust or args.wait:
            parser.error('Kế hoạch hiện tại theo dõi nhiệm vụ; không dùng điều chỉnh giờ hoặc mô phỏng chờ.')
        result=write_progress_report(tasks,args.output_dir,date.fromisoformat(args.as_of))
        print(json.dumps(dict(total_tasks=result['total_tasks'],completed=result['completed'],
                             output_dir=str(args.output_dir)),ensure_ascii=True))
        return
    result=analyze(tasks,date.fromisoformat(args.start_date),args.daily_hours)
    if args.adjust or args.wait:
        changes={key:float(value) for key,value in (x.split('=',1) for x in args.adjust)}
        waits={key:float(value) for key,value in (x.split('=',1) for x in args.wait)}
        custom=schedule(tasks,date.fromisoformat(args.start_date),args.daily_hours,changes,waits)
        result['custom_scenario']={'adjustments':changes,'handoff_lags_days':waits,**custom}
    write_report(result,tasks,args.output_dir)
    print(json.dumps(dict(core_finish=result['baseline']['finish'],
          scenarios=[dict(label=s['label'],finish=s['finish'],delta=s['project_delta_work_hours']) for s in result['scenarios']],
          output_dir=str(args.output_dir)),ensure_ascii=True))


if __name__=='__main__':
    main()
