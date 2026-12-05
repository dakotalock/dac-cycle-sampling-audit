import unittest
from fractions import Fraction as Q
from itertools import product
from recovery import worst_split, stress_at_tie, perfect_release_extra_minutes


class TestRecovery(unittest.TestCase):
    def test_accounting_identity(self):
        r, q = Q('.68'), Q('.98')
        a = r/q
        self.assertEqual((1-a)+(a-r), 1-r)
        self.assertEqual(worst_split(r,q), (1-a)/(1-r))

    def test_independent_box_extrema(self):
        r, q, e = map(Q, ('.685','.975','.05'))
        vals = [(f-a)/(f-z) for f,a,z in product(*(tuple(v*(1+s*e) for s in (-1,1)) for v in (1,r/q,r)))
                if f >= a >= z]
        self.assertEqual(worst_split(r,q,e), min(vals))

    def test_exact_tie_and_flip(self):
        r,q = Q('.685'),Q('.975')
        e = stress_at_tie(r,q)
        self.assertEqual(worst_split(r,q,e), Q(1,2))
        self.assertLess(worst_split(r,q,e+Q('.001')), Q(1,2))

    def test_perfect_release_timing(self):
        q = Q('.975')
        extra = perfect_release_extra_minutes(48,q)
        self.assertEqual(Q(1)/(48+extra), q/48)
        self.assertEqual(perfect_release_extra_minutes(48,1),0)

    def test_inputs(self):
        with self.assertRaises(ValueError):
            worst_split('.99','.98')
        with self.assertRaises(ValueError):
            perfect_release_extra_minutes(-1,'.98')
