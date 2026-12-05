import unittest
from air import budget,residual_std,leak_headroom,retrofit


class TestAir(unittest.TestCase):
    def test_purity_budget(self):
        co2=8.976*.9
        self.assertAlmostEqual(co2/(co2+budget(co2,.95)),.95)

    def test_ideal_gas_reference(self):
        self.assertAlmostEqual(residual_std(10,1013.25,273.15),10)

    def test_zero_leak_can_fail(self):
        self.assertLess(leak_headroom(8.976*.9,.95,10,50,298.15,13),0)

    def test_break_even(self):
        c=8.976*.9
        a=residual_std(10,25,298.15)+13*leak_headroom(c,.95,10,25,298.15,13)
        self.assertAlmostEqual(c/(c+a),.95)

    def test_pilot_retrofit(self):
        for y in (.50,.55):
            cut,share,leak=retrofit(y,.02,.95)
            total=(1-y)/y
            residual=.02/y
            self.assertAlmostEqual(total*(1-cut),budget(1,.95))
            self.assertAlmostEqual((total-residual)*(1-leak)+residual,budget(1,.95))
            self.assertGreater(share,.68)
