"""Verify scheduling assumptions; these are not backend/E2E demo tests."""
import sys
from pathlib import Path
import unittest
from datetime import date

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from analyze_plan import schedule, validate_tasks


def item(key,owner='TV1',reviewer='TV2',hours=1,fs=(),ff=(),prep=0,priority='P0'):
    return dict(id=key,title=key,owner=owner,reviewer=reviewer,priority=priority,
                status='Chưa bắt đầu',start='2026-11-29',due='2026-12-03',
                hours=hours,review_hours=0 if owner=='ALL' else .25,
                prep_hours=prep,start_deps=list(fs),finish_deps=list(ff))


class PlanScheduleTests(unittest.TestCase):
    def run_plan(self,tasks,**options):
        validate_tasks(tasks)
        return schedule(tasks,date(2026,11,29),**options)

    def test_one_person_is_never_double_booked(self):
        result=self.run_plan([item('A',hours=3),item('B',hours=3),item('C','TV2','TV3',2),
                             item('M01','ALL','ALL',.5)])
        occupied={p:set() for p in ('TV1','TV2','TV3')}
        for activity in result['activities']:
            for p in activity['resources']:
                slots=set(activity['work_slots'])
                self.assertFalse(occupied[p]&slots)
                occupied[p].update(slots)
        self.assertTrue(all(load['hours']<=4 for load in result['daily_load']))

    def test_fs_waits_for_completed_review(self):
        result=self.run_plan([item('A','TV1','TV3',2),item('B','TV2','TV3',1,fs=('A',))])
        nodes={x['key']:x for x in result['activities']}
        self.assertGreaterEqual(nodes['B:prepare']['start_slot'],nodes['A:review']['finish_slot'])

    def test_preparation_overlaps_but_final_work_waits_for_real_input(self):
        result=self.run_plan([item('A','TV1','TV3',3),item('B','TV2','TV3',2,ff=('A',),prep=1)])
        nodes={x['key']:x for x in result['activities']}
        self.assertLess(nodes['B:prepare']['start_slot'],nodes['A:review']['finish_slot'])
        self.assertGreaterEqual(nodes['B:finish']['start_slot'],nodes['A:review']['finish_slot'])

    def test_waiting_changes_handoff_without_inventing_labour(self):
        tasks=[item('A','TV1','TV3',1),item('B','TV2','TV3',1,fs=('A',))]
        baseline=self.run_plan(tasks)
        delayed=self.run_plan(tasks,handoff_lags_days={'A':1})
        effort=lambda r:sum(x['hours']*len(x['resources']) for x in r['activities'])
        self.assertEqual(effort(baseline),effort(delayed))
        self.assertGreater(delayed['finish_slot'],baseline['finish_slot'])

    def test_shared_checklist_counts_each_member_once(self):
        result=self.run_plan([item('M02','ALL','ALL',.5)])
        for person in ('TV1','TV2','TV3'):
            self.assertEqual(sum(x['hours'] for x in result['activities'] if person in x['resources']),.5)

    def test_cycle_and_optional_gate_are_rejected(self):
        with self.assertRaises(ValueError):
            validate_tasks([item('A',fs=('B',)),item('B',fs=('A',))])
        with self.assertRaises(ValueError):
            validate_tasks([item('A',fs=('B',)),item('B',priority='P2')])

    def test_unavailable_capacity_is_rejected(self):
        with self.assertRaises(ValueError):
            self.run_plan([item('A')],daily_hours=0)


if __name__=='__main__':
    unittest.main()
