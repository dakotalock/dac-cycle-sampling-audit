from fractions import Fraction as F
from itertools import combinations,product
import unittest
from water_checks import GAP, contrast, correction_envelope, minimum_zero_checks, optimal_checks, reach


class WaterChecks(unittest.TestCase):
    def test_medoids_against_brute_force(self):
        for n in range(1,11):
            for k in range(1,n+1):
                v=min(reach(n,a) for a in combinations(range(1,n+1),k))
                self.assertEqual(reach(n,optimal_checks(n,k)),v)

    def test_sharp_weighted_sum_against_exhaustive(self):
        obs={2:(-1,0),4:(0,1)}
        all_ok=[x for x in product(range(-4,5),repeat=4)
                if all(abs(a-b)<=1 for a,b in zip(x,x[1:])) and -1<=x[1]<=0<=x[3]<=1]
        self.assertEqual(contrast(4,obs,1,(0,0)),
                         (min(map(sum,all_ok)),max(map(sum,all_ok))))
        for path in zip(*correction_envelope(4,obs,1)):
            self.assertIn(path,all_ok)

    def test_invalid_rate_disagrees_with_measurement(self):
        with self.assertRaises(ValueError):
            correction_envelope(4,{2:(-1,-1),3:(1,1)},1)

    def test_two_are_not_enough_under_example_cap(self):
        lo,hi=GAP[1:]
        r,d=F(".02"),F(".02")
        self.assertEqual(minimum_zero_checks(30,-hi,r,d),3)
        self.assertGreater(contrast(30,{i:(-r,r) for i in optimal_checks(30,2)},d,(lo,hi))[1],0)
        self.assertEqual(contrast(30,{i:(-r,r) for i in (5,15,25)},d,(lo,hi))[1],F("-.2296"))
        self.assertIsNone(minimum_zero_checks(30,-hi,F(".08"),d))

    def test_common_offset_not_assumed_to_cancel(self):
        v=contrast(3,{1:(1,1)},0,(0,0))
        self.assertEqual(v,(3,3))


if __name__=="__main__":
    unittest.main()
