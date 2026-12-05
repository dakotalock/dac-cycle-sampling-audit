import unittest
from fractions import Fraction as Q

from gate import Ledger, scenario, thermal_kwh_per_tonne, verdict


class TestGate(unittest.TestCase):
    def test_unit_conversion(self):
        for source, expected in [('12.5', 78.90), (493, 3111.67), (639, 4033.17)]:
            self.assertAlmostEqual(float(thermal_kwh_per_tonne(source)), expected, delta=0.09)

    def test_reference_agrees_at_full_delivery(self):
        for route in ('gas', 'heat-pump'):
            a, b = [scenario(80, 300, route, share) for share in (0,1)]
            self.assertEqual(a.net(1), b.net(1))
            self.assertEqual(a.net(1), 1000*(a.retention-a.product_cost)-a.energy-a.overhead)

    def test_sign_flip_with_metered_load_structure(self):
        a, b = [scenario(80, 300, 'heat-pump', share) for share in (0,1)]
        self.assertGreater(a.net('0.9'), 0)
        self.assertLess(b.net('0.9'), 0)
        self.assertEqual(verdict([a,b], '0.9', '0.9')[2], 'unresolved')

    def test_strict_threshold(self):
        c = scenario(80, 300, 'heat-pump')
        x = c.break_even()
        self.assertEqual(c.net(x), 0)
        self.assertEqual(verdict([c], x, x)[2], 'nonpositive')
        self.assertGreater(c.net(x+Q(1,1000)), 0)
        self.assertGreater(scenario(80, 300, 'gas').break_even(), 1)

    def test_negative_slope_uses_correct_endpoint(self):
        c = Ledger(Q(1000), Q(10), Q(0), Q('0.9'), Q(0))
        self.assertIsNone(c.break_even())
        self.assertEqual(verdict([c], '0.1', '0.7'), (-80, -20, 'nonpositive'))

    def test_validation(self):
        with self.assertRaises(ValueError):
            Ledger(Q(0), Q(0), Q(-1), Q(1), Q(1))
        with self.assertRaises(ValueError):
            verdict([], 0, 1)
        with self.assertRaises(ValueError):
            scenario(80, 300, 'gas').net('1.1')


if __name__ == '__main__':
    unittest.main()
