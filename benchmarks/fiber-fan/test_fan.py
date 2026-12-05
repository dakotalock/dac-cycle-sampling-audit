import unittest
from fan import feed_density, fan_intensity, headroom


class TestFan(unittest.TestCase):
    def test_density_and_scale(self):
        c=feed_density(400,295.15,101325)
        self.assertAlmostEqual(c,0.000727,places=6)
        self.assertAlmostEqual(feed_density(800,295.15,101325),2*c)

    def test_bound_is_exact(self):
        c=feed_density(400,295.15,101325)
        for eta in (.6,.65,.7,.8):
            h=headroom(100,.68,.78,.7,eta)
            a=fan_intensity(100,.7,.68,c)
            self.assertAlmostEqual(a,fan_intensity(100+h,eta,.78,c))
            self.assertLess(a,fan_intensity(100+h+1,eta,.78,c))

    def test_fixed_equivalent_per_feed_volume(self):
        h=headroom(100,.68,.78,.7,.65,200,180)
        self.assertAlmostEqual((100/.7+200)/.68,((100+h)/.65+180)/.78)

    def test_conservative_recovery_box(self):
        worst=headroom(100,.69,.77,.7,.65)
        for a in (.67,.68,.69):
            for b in (.77,.78,.79):
                self.assertLessEqual(worst,headroom(100,a,b,.7,.65))

    def test_bad_inputs(self):
        with self.assertRaises(ValueError):
            fan_intensity(100,1.1,.7,.001)
        with self.assertRaises(ValueError):
            feed_density(200,0,101325)
