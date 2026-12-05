import unittest
from product import pooled, allowable_inert, min_work_kwh_t


class TestProduct(unittest.TestCase):
    def test_nominal_mass_balance(self):
        c,n,y=pooled(1000,33,400,.68,1000,13)
        self.assertAlmostEqual(c,8.976)
        self.assertEqual(n,13000)
        self.assertAlmostEqual(y,8.976/13008.976)

    def test_cooling_dilutes_if_carbon_fixed(self):
        self.assertLess(pooled(1000,33,400,.68,1000,15)[2],
                        pooled(1000,33,400,.68,1000,13)[2])

    def test_purity_exact_inert_cap(self):
        for p in (.5,.9,.95,1):
            c=8.976
            n=allowable_inert(c,p)
            self.assertAlmostEqual(c/(c+n),p)

    def test_zero_without_composition_change(self):
        self.assertAlmostEqual(min_work_kwh_t(.001,.001,.9),0,places=8)

    def test_pure_separation_matches_entropy(self):
        import math
        from product import R,M_CO2
        y=.25
        expected=-(math.log(y)+3*math.log(1-y))*R*295.15/(3600*M_CO2)
        self.assertAlmostEqual(min_work_kwh_t(y,1,1),expected)

    def test_more_enrichment_needs_more_work_under_fixed_recovery(self):
        self.assertGreater(min_work_kwh_t(.00069,.95,.9),
                           min_work_kwh_t(.00069,.8,.9))

    def test_invalid_parameters(self):
        with self.assertRaises(ValueError):
            min_work_kwh_t(.5,.4,.9)
        with self.assertRaises(ValueError):
            pooled(0,33,400,.68,1000,13)
