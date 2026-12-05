import unittest
from dataclasses import replace
from fractions import Fraction
from itertools import product
from math import ceil

from assay import Batch, BATCHES, POOLED, REQUIRED, one_assay, qualified_bounds, verdict


class AssayTests(unittest.TestCase):
    def test_exhaustive_unequal_volume_domains(self):
        n = 0
        for volumes in ((2, 3), (1, 4), (2, 3, 4)):
            intervals = product(*[[(a,b) for a in range(v+1) for b in range(a,v+1)] for v in volumes])
            for boxes in intervals:
                batches = [Batch(v, *x) for v,x in zip(volumes, boxes)]
                purity = Fraction(2, 3)
                worlds = [(sum(xs), sum(x for x,v in zip(xs, volumes) if x >= ceil(v*purity)))
                          for xs in product(*[range(a,b+1) for a,b in boxes])]
                for lo in range(sum(volumes)+1):
                    for hi in (lo, min(sum(volumes),lo+2)):
                        xs = [q for t,q in worlds if lo <= t <= hi]
                        expected = (min(xs), max(xs)) if xs else None
                        self.assertEqual(qualified_bounds(batches,(lo,hi),purity), expected)
                        n += 1
        self.assertEqual(n, 19260)

    def test_known_equal_volume_limit(self):
        self.assertEqual(qualified_bounds([Batch(100,0,100)]*2,(190,190)), (96,190))

    def test_only_batch_three_ideal_assay_settles_primary_fixture(self):
        got = [one_assay(BATCHES, POOLED, REQUIRED, i) for i in range(5)]
        self.assertEqual([x["unresolved"] for x in got], [6,6,0,6,6])
        self.assertEqual(got[2], {"advance": 4, "keep baseline": 2, "unresolved": 0})

    def test_noise_can_defeat_even_five_assays_and_exact_pool(self):
        y = (153,155,156,151,156)
        lower = (153,155,156,151,156)
        upper = (152,155,157,151,156)
        self.assertEqual(sum(lower), sum(upper))
        def q(xs):
            return sum(x for x,b in zip(xs,BATCHES) if x*100 >= 95*b.volume)
        self.assertLess(q(lower), REQUIRED)
        self.assertGreaterEqual(q(upper), REQUIRED)
        for xs in [lower, upper]:
            self.assertTrue(all(b.lo<=x<=b.hi and abs(x-r)<=1 for x,r,b in zip(xs,y,BATCHES)))
        batches = [replace(b,lo=max(b.lo,r-1),hi=min(b.hi,r+1)) for b,r in zip(BATCHES,y)]
        self.assertEqual(verdict(qualified_bounds(batches,(771,771)),REQUIRED), "unresolved")

    def test_straddling_second_batch_blocks_one_assay_guarantee(self):
        batches = [*BATCHES[:3], replace(BATCHES[3], lo=146), BATCHES[4]]
        self.assertGreater(min(one_assay(batches,POOLED,REQUIRED,i)["unresolved"] for i in range(5)),0)

    def test_pooling_can_help_for_tighter_efficiency_target(self):
        exact = [*BATCHES[:2], Batch(165,157,157), *BATCHES[3:]]
        self.assertEqual(verdict(qualified_bounds(exact,POOLED),770), "advance")
        self.assertEqual(verdict(qualified_bounds(exact,(0,799)),770), "unresolved")


if __name__ == "__main__":
    unittest.main()
