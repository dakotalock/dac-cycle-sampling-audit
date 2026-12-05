import unittest
from fractions import Fraction as F
from coverage import bulk_interval, precision_limit


class TestCoverage(unittest.TestCase):
    def test_complete_and_missing(self):
        self.assertEqual(bulk_interval(0, 166, 170, 0, 400), (166, 170))
        self.assertEqual(bulk_interval(1, 166, 170, 0, 400), (0, 400))

    def test_extremes_attainable(self):
        self.assertEqual(bulk_interval('0.1', 166, 170, 0, 400), (F('149.4'), 193))

    def test_exact_precision_limit(self):
        f = precision_limit(4, 400, '16.8')
        self.assertEqual(f, F(37, 495))
        lo, hi = bulk_interval(f, 166, 170, 0, 400)
        self.assertEqual((hi-lo)/2, F('16.8'))
        lo, hi = bulk_interval(f+F(1, 1000), 166, 170, 0, 400)
        self.assertGreater((hi-lo)/2, F('16.8'))

    def test_impossible_full_coverage_and_flat_width(self):
        self.assertIsNone(precision_limit(40, 400, '16.8'))
        self.assertEqual(precision_limit(4, 4, 2), 1)

    def test_input_rejects_invalid(self):
        with self.assertRaises(ValueError):
            bulk_interval('1.1', 166, 170, 0, 400)
        with self.assertRaises(ValueError):
            precision_limit(4, 2, 3)
