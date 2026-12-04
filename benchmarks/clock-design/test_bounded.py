from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path
import json
import random
import unittest

import affine
import bounded
from planner import Case
from test_affine import representatives

HERE=Path(__file__).parent


def brute(times,a,b,k,marks):
    # Slower independent two-coordinate sweep; use every marker cone bound.
    a_breaks=[t-a for t in times]
    y_lines={(t-b,0) for t in times}|{(-k*(b-a),1),(k*(b-a),1)}
    for t,lo,hi in marks:
        a_breaks.extend([lo-k*abs(a-t),hi+k*abs(a-t)])
        y_lines.update([(lo-k*abs(b-t),0),(hi+k*abs(b-t),0)])
    for (p,q),(r,s) in combinations(y_lines,2):
        if q!=s: a_breaks.append((r-p)/(q-s))
    ranks=set()
    for x in representatives(a_breaks):
        if not all(lo-k*abs(a-t)<=x<=hi+k*abs(a-t) for t,lo,hi in marks):
            continue
        for y in representatives(p+q*x for p,q in y_lines):
            if abs(x-y)>k*(b-a): continue
            if all(lo-k*abs(b-t)<=y<=hi+k*abs(b-t) for t,lo,hi in marks):
                ranks.add((sum(t<a+x for t in times),sum(t<b+y for t in times)))
    return ranks


class BoundedTests(unittest.TestCase):
    def test_all_three_exact_markers_can_hide_a_miss(self):
        case=Case.parse(json.loads((HERE/'changing-example.json').read_text()))
        ms=affine.parse_markers(json.loads((HERE/'changing-markers.json').read_text()))
        r=Q(1,10)
        self.assertEqual(affine.solve(case,(-r,r),ms)['cost'],0)
        self.assertEqual(bounded.audit(case,r,[],ms)['status'],'coverage_failed')
        self.assertEqual(bounded.audit(case,Q(1,20),[],ms)['status'],'covered')
        self.assertEqual(bounded.audit(case,Q(51,1000),[],ms)['status'],'coverage_failed')
        report=json.loads((HERE/'changing-result.json').read_text())
        self.assertEqual(bounded.solve(case,r,ms),report)
        self.assertEqual(bounded.verify(case,r,ms,report),1)
        report['cost']=0
        with self.assertRaises(ValueError):
            bounded.verify(case,r,ms,report)

    def test_original_sync_illustration_retains_cost_four(self):
        c=Case.parse(json.loads((HERE/'example.json').read_text()))
        ms=affine.parse_markers(json.loads((HERE/'sync-example.json').read_text()))
        r=Q(1,100)
        self.assertEqual(bounded.verify(c,r,ms,bounded.solve(c,r,ms)),4)

    def test_contradiction_not_success(self):
        c=Case.parse(dict(offset=[0,0],existing=[],candidates=[],
                          windows=[dict(label='w',start=0,stop=3,need=1)]))
        ms=affine.parse_markers([dict(controller=2,logger=3,error='1/4')])
        r=bounded.solve(c,Q(1,4),ms)
        self.assertEqual(r['status'],'inconsistent_clock_calibration')
        self.assertEqual(Q(r['witness']['max_offset_change']),Q(1,2))

    def test_witness_full_clock_and_sweep_oracle(self):
        rng=random.Random(201475)
        for _ in range(140):
            rate=Q(rng.randrange(5),8)
            ts=tuple(sorted(map(Q,rng.sample(range(-9,12),rng.randrange(9)))))
            a=Q(rng.randrange(-3,4),2); b=a+Q(rng.randrange(1,8),2)
            marks=[(Q(0),Q(-1),Q(1))]
            # Produce consistent intervals, including singular exact timestamps.
            for t in (-3,0,2,4):
                x=rate*abs(t)/2
                marks.append((Q(t),x-Q(rng.randrange(3),8),x+Q(rng.randrange(3),8)))
            self.assertIsNone(bounded.conflict(marks,rate))
            oracle=brute(ts,a,b,rate,marks)
            f=list(bounded.frontier(ts,a,b,rate,marks))
            self.assertEqual({i:j for i,j,_ in f},{i:min(j for k,j in oracle if k==i) for i,_ in oracle})
            for i,j,(x,y) in f:
                knot=[tuple(map(Q,p)) for p in bounded.full_clock(marks,rate,a,b,x,y)]
                self.assertTrue(all(abs(v-u)<=rate*(t-s) for (s,u),(t,v) in zip(knot,knot[1:])))
                vals=dict(knot)
                self.assertTrue(all(lo<=vals[t]<=hi for t,lo,hi in marks))
                self.assertEqual((vals[a],vals[b]),(x,y))


if __name__=='__main__':
    unittest.main()
