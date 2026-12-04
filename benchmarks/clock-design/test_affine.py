from fractions import Fraction as Q
from itertools import combinations, product
from pathlib import Path
import json
import random
import unittest

import affine
from planner import Case, solve as shift_solve

HERE=Path(__file__).parent


def representatives(points):
    points=sorted(set(points))
    return points+[(a+b)/2 for a,b in zip(points,points[1:])]


def arrangement(times,a,b,offset,drift):
    """Independent, slower arrangement sweep, retaining edges and vertices."""
    lines={(offset[0],0),(offset[1],0)}
    lines.update((x-t,-t) for x in times for t in (a,b))
    slopes=set(drift)
    for (p,q),(r,s) in combinations(lines,2):
        if q!=s:
            c=(r-p)/(q-s)
            if drift[0]<=c<=drift[1]:
                slopes.add(c)
    pairs=set()
    for c in representatives(slopes):
        offsets={p+q*c for p,q in lines if offset[0]<=p+q*c<=offset[1]}
        for d in representatives(offsets):
            l,h=(1+c)*a+d,(1+c)*b+d
            # Deliberately do not reuse the production membership operation.
            pairs.add((sum(t<l for t in times),sum(t<h for t in times)))
    return pairs


class AffineTests(unittest.TestCase):
    def test_rooks_corner_counterexample(self):
        c=Case.parse(dict(offset=[0,1],existing=[0,1],candidates=[],
                          windows=[dict(label='w',start=0,stop=1,need=1)]))
        d=(Q(-1,10),Q(1,10))
        for o,s in product(c.offset,d):
            u,v=affine.in_window(c.existing,0,1,o,s)
            self.assertGreaterEqual(v-u,1)
        result=affine.audit(c,d,[])
        self.assertEqual(result['windows'][0]['minimum_count'],0)
        self.assertEqual(affine.audit(c,(Q(0),Q(0)),[])['status'],'covered')

    def test_exact_vs_arrangement_including_degenerate_boxes(self):
        rng=random.Random(637)
        for _ in range(170):
            ts=tuple(sorted(Q(i,2) for i in rng.sample(range(-8,13),rng.randint(0,9))))
            a=Q(rng.randint(-5,5),2); b=a+Q(rng.randint(1,6),2)
            offset=tuple(sorted(Q(rng.randint(-8,8),4) for _ in range(2)))
            drift=tuple(sorted(Q(rng.randint(-3,3),4) for _ in range(2)))
            brute=arrangement(ts,a,b,offset,drift)
            minima={i:min(j for k,j in brute if k==i) for i,_ in brute}
            fast={i:j for i,j,_ in affine.frontier(ts,a,b,offset,drift)}
            self.assertEqual(fast,minima)

    def test_half_open_endpoint_and_slope_validation(self):
        times=(Q(0),Q(1),Q(2))
        exact=list(affine.frontier(times,Q(1),Q(2),(Q(0),Q(0)),(Q(0),Q(0))))
        self.assertEqual(exact,[(1,2,(0,0))])
        with self.assertRaises(ValueError):
            affine.parse_drift(['-1','0'])

    def test_exact_optima_vs_exhaustive_subsets(self):
        rng=random.Random(17963)
        for _ in range(80):
            u=rng.sample(range(-3,9),rng.randint(1,8)); ex=u[:2]
            c=Case.parse(dict(offset=[0,'1/2'],existing=ex,
                candidates=[dict(time=t,cost=rng.randrange(5)) for t in u[2:]],
                windows=[dict(label='w',start=0,stop=4,need=rng.randrange(4)),
                         dict(label='q',start=3,stop=7,need=rng.randrange(3))]))
            d=(Q(-1,8),Q(1,8))
            all_ts=sorted(Q(t) for t in u)
            blocks=[(k,arrangement(all_ts,a,b,c.offset,d)) for _,a,b,k in c.windows]
            prices=dict(c.offers)
            costs=[]
            for mask in product((0,1),repeat=len(c.offers)):
                chosen={t for t,on in zip(prices,mask) if on}
                included=chosen|set(ex)
                if all(all(sum(t in included for t in all_ts[i:j])>=k for i,j in q)
                       for k,q in blocks):
                    costs.append(sum(prices[t] for t in chosen))
            r=affine.solve(c,d)
            if costs:
                self.assertEqual(r['cost'],min(costs))
                self.assertEqual(affine.verify(c,d,r),min(costs))
            else:
                self.assertEqual(r['status'],'impossible_with_available_times')

    def test_published_example_and_tampered_certificate(self):
        c=Case.parse(json.loads((HERE/'example.json').read_text()))
        before=shift_solve(c)
        d=(Q(-1,100),Q(1,100))
        self.assertEqual(before['cost'],10)
        self.assertEqual(affine.audit(c,d,list(map(Q,before['selected_times'])))['status'],
                         'coverage_failed')
        report=json.loads((HERE/'affine-example.json').read_text())
        self.assertEqual(affine.solve(c,d),report)
        self.assertEqual(affine.verify(c,d,report),18)
        self.assertEqual(affine.solve(c,(Q(-1,6),Q(1,6)))['cost'],18)
        self.assertEqual(affine.solve(c,(Q(-167,1000),Q(167,1000)))['status'],
                         'impossible_with_available_times')
        report['cost']-=1
        with self.assertRaises(ValueError):
            affine.verify(c,d,report)


if __name__=='__main__':
    unittest.main()
