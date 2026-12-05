import unittest
from fractions import Fraction as Q
from audit import crossing, interp, series


class TestAudit(unittest.TestCase):
    def test_reported_points_cross_at_20_513(self):
        t=crossing([(Q('20.33333'),Q('93.3')),(Q('20.66667'),Q('96.45'))],95)
        self.assertAlmostEqual(float(t),20.513227778,places=8)

    def test_stays_in_domain(self):
        self.assertEqual(interp([(Q(1),Q(10)),(Q(3),Q(30))],Q(2)),20)
        with self.assertRaises(ValueError):
            interp([(Q(1),Q(10)),(Q(3),Q(30))],Q(0))

    def test_ignores_header_and_empty_cells(self):
        self.assertEqual(series([('time','volume'),(1,2),(None,None)],0),[(1,2)])

    def test_does_not_hide_recrossing(self):
        with self.assertRaises(ValueError):
            crossing([(0,90),(1,96),(2,90)],95)


if __name__=='__main__':
    unittest.main()
