from copy import deepcopy
from fractions import Fraction as Q
from pathlib import Path
import json
import unittest

from audit import Exposure, audit, solve_square


SPECS = json.loads(Path(__file__).with_name('examples.json').read_text())


class Tests(unittest.TestCase):
    def test_ranking(self):
        self.assertEqual(audit(SPECS['early_only'])['status'], 'both_rankings_possible')
        r = audit(SPECS['early_plus_late'])
        self.assertEqual(r['status'], 'a_strictly_higher')
        self.assertEqual(r['mass_a'], [15,18])
        self.assertEqual(r['mass_b'], [Q(40,3),16])
        self.assertEqual([p[0] for p in r['bounds']['a_minus_b_score']], [Q(1,10),Q(3,5)])
        self.assertEqual(audit(SPECS['late_boundary'])['status'], 'one_ranking_or_tie')
        self.assertEqual(audit(SPECS['both_uncertain'])['status'], 'a_strictly_higher')

    def test_all_witnesses_against_original_model(self):
        for s in SPECS.values():
            a, b = Exposure(s['a']), Exposure(s['b'])
            for key, ends in audit(s)['bounds'].items():
                for score, law in ends:
                    self.assertEqual(sum(p for _,p in law), 1)
                    self.assertTrue(all(0<=d<=Q(s['max_delay']) and p>0 for d,p in law))
                    ev=lambda f:sum(p*f.fraction(d) for d,p in law)
                    for c in s['calibrations']:
                        lo, hi = map(Q,c['fraction_band'])
                        self.assertTrue(lo <= ev(Exposure(c)) <= hi)
                    want={'fraction_a':ev(a),'fraction_b':ev(b),
                          'a_minus_b_score':Q(s['a']['observed'])*ev(b)-Q(s['b']['observed'])*ev(a)}
                    self.assertEqual(score,want[key])

    def test_independent_dense_pointwise_certificate(self):
        s=SPECS['early_plus_late']
        a,b=Exposure(s['a']),Exposure(s['b'])
        early,late=map(Exposure,s['calibrations'])
        for i in range(801):
            x=Q(i,100)
            score=9*b.fraction(x)-8*a.fraction(x)
            self.assertLessEqual(5*early.fraction(x)-4*late.fraction(x),score)
            self.assertLessEqual(score,late.fraction(x))

    def test_bad_calibration_and_nonidentifiability(self):
        s=deepcopy(SPECS['early_only'])
        s['calibrations'].append(dict(s['calibrations'][0],fraction_band=[1,1]))
        self.assertEqual(audit(s)['status'],'calibration_infeasible')
        s['calibrations']=[dict(s['calibrations'][0],fraction_band=[0,1])]
        self.assertEqual(audit(s)['status'],'positive_recovery_not_certified')

    def test_singular_and_short_delay(self):
        self.assertIsNone(solve_square([[1,1],[2,2]],[1,2]))
        s=deepcopy(SPECS['early_only'])
        s['max_delay']=0
        s['calibrations'][0]['fraction_band']=[1,1]
        r=audit(s)
        self.assertEqual(r['knots'],[0])
        self.assertEqual(r['mass_a'],[9,9])


if __name__=='__main__':
    unittest.main()
