from copy import deepcopy
from fractions import Fraction as Q
from pathlib import Path
import json
import unittest

from audit import Exposure
from shape_budget import clip, shape_budget

HERE = Path(__file__).parent
BASE = json.loads((HERE/'examples.json').read_text())
ENVELOPES = json.loads((HERE/'shape_examples.json').read_text())


class ShapeTests(unittest.TestCase):
    def test_exact_rectangles(self):
        for key,x,y in [('early_plus_late',Q(1,4),Q(1,3)),
                         ('both_uncertain',Q(5,44),Q(7,33))]:
            got = shape_budget(BASE[key],ENVELOPES[key])
            self.assertEqual(got['equal_budgets']['radius'],x)
            self.assertEqual(got['b_only']['radius'],y)
            self.assertEqual(got['closure_of_nonnegative_region'],[(0,0),(x,0),(x,y),(0,y)])
        self.assertEqual(shape_budget(BASE['early_only'],ENVELOPES['early_only'])
                         ['closure_of_nonnegative_region'],[])

    def test_replay_tie_and_strict_reversal_witnesses(self):
        for key in ('early_plus_late','both_uncertain'):
            ex,env = BASE[key],ENVELOPES[key]
            result = shape_budget(ex,env)
            a,b = [Exposure(ex[k]) for k in ('a','b')]
            e = Exposure(dict(stop=a.stop,profile=env['a']['early']))
            l = Exposure(dict(stop=b.stop,profile=env['b']['late']))
            for field, direction in [('equal_budgets',(1,1)),('a_only',(1,0)),('b_only',(0,1))]:
                boundary=result[field]
                law=boundary['delay_law']
                self.assertEqual(sum(w for _,w in law),1)
                for c in ex['calibrations']:
                    lo,hi=map(Q,c['fraction_band'])
                    self.assertTrue(lo<=sum(w*Exposure(c).fraction(d) for d,w in law)<=hi)
                r=boundary['radius']
                for t,comparison in [(r,0),(r+Q(1,100),-1)]:
                    x,y=[t*v for v in direction]
                    aa=sum(w*((1-x)*a.fraction(d)+x*e.fraction(d)) for d,w in law)
                    bb=sum(w*((1-y)*b.fraction(d)+y*l.fraction(d)) for d,w in law)
                    diff=Q(ex['a']['observed'])/aa-Q(ex['b']['observed'])/bb
                    self.assertEqual((diff>0)-(diff<0),comparison)

    def test_independent_pointwise_formula_on_exact_cells(self):
        ex=BASE['early_plus_late']
        a,b=map(Exposure,[ex['a'],ex['b']])
        e,l=map(Exposure,ex['calibrations'])
        ea=Exposure(dict(stop=a.stop,profile=ENVELOPES['early_plus_late']['a']['early']))
        lb=Exposure(dict(stop=b.stop,profile=ENVELOPES['early_plus_late']['b']['late']))
        knots={Q(0),Q(8)}|{f.stop-t for f in (a,b,e,l,ea,lb) for t in f.x if 0<f.stop-t<8}
        for i in range(11):
            for j in range(11):
                x,y=Q(i,10),Q(j,10)
                m=max(4+4*x,Q(7,2)+Q(9,2)*y)
                for d in knots:
                    s=9*((1-y)*b.fraction(d)+y*lb.fraction(d))-8*((1-x)*a.fraction(d)+x*ea.fraction(d))
                    self.assertGreaterEqual(s,(1+m)*e.fraction(d)-m*l.fraction(d))
                worst=7 if m==4+4*x else 6
                self.assertEqual(9*((1-y)*b.fraction(worst)+y*lb.fraction(worst))
                                 -8*((1-x)*a.fraction(worst)+x*ea.fraction(worst)), -m)

    def test_rejects_outside_envelope_and_handles_degenerate_clip(self):
        bad=deepcopy(ENVELOPES['early_plus_late'])
        bad['a']['early']=[[1,0],[2,1]]
        with self.assertRaises(ValueError):
            shape_budget(BASE['early_plus_late'],bad)
        poly=[(Q(0),Q(0)),(Q(1),Q(0)),(Q(1),Q(1)),(Q(0),Q(1))]
        self.assertEqual(clip(clip(poly,(0,1,0)),(0,0,1)),[(0,0)])


if __name__ == '__main__':
    unittest.main()
