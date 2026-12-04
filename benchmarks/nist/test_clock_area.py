from fractions import Fraction as Q
import json
import os
from pathlib import Path
import unittest

from clock_area import ExactCurve,extrema,warp_envelope,run

HERE=Path(__file__).parent


def curve(pts):
    return ExactCurve([(Q(a),Q(b)) for a,b in pts])


class ClockAreaTests(unittest.TestCase):
    def test_peak_fraction_and_interior_stationary_shift(self):
        c=curve([(0,0),(1,0),('3/2',1),(2,0),(3,0)])
        self.assertEqual(warp_envelope(c,1,2,Q(1,10)),[Q(8,25),Q(17,25)])
        lo,hi=extrema([(1,c)],Q(1),Q(2),Q(1,4))
        self.assertEqual(hi,(Q(1,2),Q(0)))
        self.assertEqual(lo[0],Q(7,16))
        self.assertEqual(extrema([(1,c),(-1,c)],Q(1),Q(2),Q(1,4))[1][0],0)

    def test_jump_and_zero_displacement(self):
        c=curve([(0,0),(1,0),(1,1),(3,1)])
        self.assertEqual(warp_envelope(c,Q(1),Q(2),Q(1,4)),[Q(3,4),Q(1)])
        self.assertEqual(warp_envelope(c,Q(0),Q(2),Q(0)),[Q(1),Q(1)])
        self.assertEqual(c.variation(Q(0),Q(1)),1)
        self.assertEqual(c.integral(Q(0),Q(1)),0)

    def test_results_ordering_and_scale(self):
        data=json.loads((HERE/'clock-area-results.json').read_text())
        for windows in data.values():
            for metrics in windows.values():
                for d in ('0.0058','0.0201','0.25','1'):
                    r=metrics[d]
                    self.assertLessEqual(r['shared_worst_pct'],r['independent_worst_pct'])
                    self.assertLessEqual(r['independent_worst_pct'],r['arbitrary_independent_warp_worst_pct'])
                    self.assertLessEqual(r['arbitrary_independent_warp_worst_pct'],r['variation_bound_pct'])
        r=data['3a']['1_to_140']
        self.assertLess(r['0.0201']['arbitrary_independent_warp_worst_pct'],0.3)
        self.assertGreater(r['dense_blank_sparse_sorbent_worst_pct']['60'],60)

    @unittest.skipUnless(os.getenv('NIST_PDF'),'set NIST_PDF for original-figure replay')
    def test_original_pdf_replay(self):
        self.assertEqual(run(os.environ['NIST_PDF']),json.loads((HERE/'clock-area-results.json').read_text()))


if __name__=='__main__':
    unittest.main()
