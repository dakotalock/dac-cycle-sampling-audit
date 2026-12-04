import json
import os
from fractions import Fraction as Q
from pathlib import Path
import unittest

from reconcile import analyze,band,parse

HERE=Path(__file__).parent


class AuditTest(unittest.TestCase):
    def test_accept_both_display_ties(self):
        self.assertEqual(band('3.3'),(Q(13,4),Q(67,20)))
        self.assertIn('13/4',analyze(5,'0.052','3.3','0.170')['literal_joint_fits'])

    def test_joint_columns_expose_366(self):
        r=analyze(8,'0.079','3.3','0.261')
        self.assertEqual(r['printed_E_only_fits'],['13/4'])
        self.assertEqual(r['literal_joint_fits'],[])
        self.assertEqual(r['smallest_absolute_aggregate_adjustment'],'17/636')

    def test_count_only_and_duty_loss_are_different(self):
        a=analyze(13,'0.080','6.9','0.552')
        b=analyze(12,'0.522','3.5','1.826')
        self.assertIsNone(a['smallest_drop_in_count_only'])
        self.assertEqual(b['smallest_drop_in_count_only'],1)
        self.assertEqual(Q(b['least_duty_loss_cap']),Q(1033,11473))
        original=Q(b['all_on_equivalent_at_duty_threshold'])
        self.assertEqual(1+(original-1)*(1-Q(b['least_duty_loss_cap'])),
                         Q(b['joint_equivalent_interval'][1]))

    @unittest.skipUnless(os.getenv('FLOHR_PDF'),'set FLOHR_PDF for original PDF replay')
    def test_original_pdf(self):
        r=parse(os.environ['FLOHR_PDF'])
        self.assertEqual(r,json.loads((HERE/'results.json').read_text()))
        self.assertEqual([k for k,v in r.items() if v['status']!='literal_fit'],
                         ['366','372','375'])


if __name__=='__main__':
    unittest.main()
