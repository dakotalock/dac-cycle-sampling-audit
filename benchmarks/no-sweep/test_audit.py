import unittest
from fractions import Fraction as F
from audit import feed_mmol, feed_release_range, kwh_per_t


class TestAudit(unittest.TestCase):
    def test_feed_units(self):
        self.assertEqual(feed_mmol(4,300,400,24),20)

    def test_release_range(self):
        lo,hi=feed_release_range(10,".421",4,300,400,510,24)
        self.assertEqual(hi,F(421,2000))
        self.assertEqual(lo/hi,F(40,51))

    def test_normal_reference_sensitivity(self):
        a=feed_release_range(10,".421",4,300,400,510,"22.414")
        b=feed_release_range(10,".421",4,300,400,510,"22.711")
        self.assertGreater(b[0],a[0])

    def test_energy_conversion(self):
        self.assertEqual(kwh_per_t("0.1584342"),1)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            feed_release_range(10,".421",4,300,510,400)
