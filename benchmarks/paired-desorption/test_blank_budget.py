from fractions import Fraction as Q
import json
import os
from pathlib import Path
import random
import unittest

from blank_budget import fit, replay, verify

HERE=Path(__file__).parent


class BlankTests(unittest.TestCase):
    def test_switching_runs_can_force_twice_the_correction(self):
        y=[[0,3,3],[0,0,3]]
        self.assertEqual([fit([r],[0])['minimum'] for r in y],[3,3])
        f=fit(y,[0,0])
        self.assertEqual(f['minimum'],6)
        self.assertEqual(f['path'],[(0,1,0),(1,2,1)])
        verify(y,[0,0],f)

    def test_later_drawup_has_two_sided_allowance(self):
        y=[[5,0,4]]
        r=fit(y,[0])
        self.assertEqual(r['minimum'],2)
        self.assertEqual(r['kind'],'between_readings')
        self.assertEqual(r['blank'],[0,-2,2])
        verify(y,[0],r)

    def test_nonincreasing_and_invalid(self):
        self.assertEqual(fit([[3,2,1],[8,8,2]],[0,0])['minimum'],0)
        with self.assertRaises(ValueError): fit([[2],[2,1]],[0,0])
        with self.assertRaises(ValueError): fit([[2]],[-1])

    def test_linear_time_dp_against_quadratic_reference(self):
        rng=random.Random(20261204)
        for _ in range(180):
            n=rng.randint(1,12)
            y=[[rng.randint(-4,6) for _ in range(n)] for k in range(rng.randint(1,4))]
            e=[Q(rng.randint(0,4),3) for _ in y]
            g,a=[0],[0]
            for j in range(1,n):
                w=[max(row[j]-row[i]-2*ep for row,ep in zip(y,e))
                   for i in range(j)]
                g.append(max([0]+[g[i]+w[i] for i in range(j)]))
                a.append(max(a[i]+w[i] for i in range(j)))
            f=fit(y,e)
            self.assertEqual(f['minimum'],max(max(a),Q(max(g))/2))
            verify(y,e,f)

    @unittest.skipUnless(os.getenv('SUPPORT_PDF'),'set SUPPORT_PDF for original-figure replay')
    def test_source_replay(self):
        self.assertEqual(replay(Path(os.environ['SUPPORT_PDF'])),
                         json.loads((HERE/'blank_results.json').read_text()))


if __name__=='__main__':
    unittest.main()
