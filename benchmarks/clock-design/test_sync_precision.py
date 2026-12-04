from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path
import json
import random
import unittest

import affine
from planner import Case,solve as shift_solve
from sync_precision import critical_extra
from test_affine import representatives

HERE=Path(__file__).parent


def padded(markers,z):
    return [(t,s,e+z) for t,s,e in markers]


class SyncTests(unittest.TestCase):
    def test_public_fixture(self):
        case=Case.parse(json.loads((HERE/'example.json').read_text()))
        d=(Q(-1,100),Q(1,100))
        ms=affine.parse_markers(json.loads((HERE/'sync-example.json').read_text()))
        old=list(map(Q,shift_solve(case)['selected_times']))
        self.assertEqual(affine.audit(case,d,old)['status'],'coverage_failed')
        self.assertEqual(affine.audit(case,d,old,ms)['status'],'covered')
        report=affine.solve(case,d,ms)
        self.assertEqual(affine.verify(case,d,report,ms),4)
        b=critical_extra(case,d,old,ms)
        self.assertEqual(b['critical_extra'],'7/10')
        self.assertTrue(b['safe_at_equality'])
        self.assertEqual(affine.audit(case,d,old,padded(ms,Q(7,10)))['status'],'covered')
        self.assertEqual(affine.audit(case,d,old,padded(ms,Q(701,1000)))['status'],'coverage_failed')

    def test_threshold_closed_or_open(self):
        w=[dict(label='w',start=0,stop=1,need=1)]
        d=(Q(0),Q(0))
        a=Case.parse(dict(windows=w,offset=['-1/2','1/2'],existing=[0],candidates=[]))
        b=Case.parse(dict(windows=w,offset=[0,1],existing=[1],candidates=[]))
        open_=critical_extra(a,d,[],[(Q(0),Q(-1,4),Q(0))])
        closed=critical_extra(b,d,[],[(Q(0),Q(1,2),Q(0))])
        self.assertEqual(open_['critical_extra'],'1/4')
        self.assertTrue(open_['safe_at_equality'])
        self.assertEqual(closed['critical_extra'],'1/2')
        self.assertFalse(closed['safe_at_equality'])
        self.assertEqual(closed['witness']['count'],0)

    def test_empty_clock_set_is_not_a_pass(self):
        case=Case.parse(dict(windows=[dict(label='w',start=0,stop=1,need=1)],
                             offset=[0,2],existing=[0],candidates=[]))
        ms=[(Q(0),Q(0),Q(0)),(Q(0),Q(1),Q(0))]
        d=(Q(0),Q(0))
        for f in (affine.audit,critical_extra):
            self.assertEqual(f(case,d,[],ms)['status'],'inconsistent_clock_calibration')
        self.assertEqual(affine.solve(case,d,ms)['status'],'inconsistent_clock_calibration')

    def test_strips_against_arrangement(self):
        rng=random.Random(505)
        d=(Q(-1,4),Q(1,4))
        box=(Q(-1),Q(1))
        for _ in range(90):
            a=Q(rng.randint(-3,3),2); b=a+Q(rng.randint(1,5),2)
            ts=sorted(Q(i,2) for i in rng.sample(range(-6,10),rng.randint(0,6)))
            ms=[(t,t+Q(rng.randint(-4,4),8),Q(rng.randint(0,4),8)) for t in (Q(0),Q(2))]
            lines={(box[0],0),(box[1],0)}
            lines.update((t-c,-c) for t in ts for c in (a,b))
            lines.update((s-t+sign*e,-t) for t,s,e in ms for sign in (-1,1))
            vv=set(d)
            for (p,q),(r,s) in combinations(lines,2):
                if q!=s and d[0]<=(r-p)/(q-s)<=d[1]: vv.add((r-p)/(q-s))
            pairs=set()
            for c in representatives(vv):
                for o in representatives(p+q*c for p,q in lines if box[0]<=p+q*c<=box[1]):
                    if all(abs(o+(1+c)*t-s)<=e for t,s,e in ms):
                        l,h=(1+c)*a+o,(1+c)*b+o
                        pairs.add((sum(t<l for t in ts),sum(t<h for t in ts)))
            fast={i:j for i,j,_ in affine.frontier(ts,a,b,box,d,ms)}
            self.assertEqual(fast,{i:min(j for k,j in pairs if k==i) for i,_ in pairs})

    def test_joint_markers_not_equivalent_to_extreme_parameter_ranges(self):
        c=Case.parse(dict(windows=[dict(label='w',start=0,stop=1,need=1)],
                          offset=[0,1],existing=[0,1],candidates=[]))
        d=(Q(-1,10),Q(1,10))
        ms=[(Q(1),Q(9,8),Q(3,40))]
        self.assertEqual(affine.audit(c,d,[],ms)['status'],'covered')
        # Same extrema projected separately keep offset in [0, .3] and drift in [-.1,.1].
        box=Case((Q(0),Q(3,10)),c.existing,c.offers,c.windows)
        self.assertEqual(affine.audit(box,d,[])['status'],'coverage_failed')


if __name__=='__main__':
    unittest.main()
