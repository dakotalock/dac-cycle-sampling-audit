import unittest
from collections import Counter
from fractions import Fraction as Q
from itertools import permutations, product

from assay import direct, drift_kernel, radius, rankings, residual, weights


class TestAssay(unittest.TestCase):
    def test_schedule_comparison_exact(self):
        self.assertEqual(Counter(k for k, _ in rankings()), {Q(1,2):2, Q(2):2, Q(5,2):2})
        balanced = []
        for o in sorted(set(map(''.join, permutations('LLMMHH')))):
            if len({sum(i for i,l in enumerate(o) if l == a) for a in 'LMH'}) == 1:
                balanced.append(o)
        self.assertEqual(sorted(balanced), sorted(s for _,s in rankings()))

    def test_affine_drift_and_affine_energy_cancel(self):
        o = 'HMLLMH'
        energy = {'L':500,'M':550,'H':600}
        self.assertEqual(residual(o,[energy[a]+13+3*i for i,a in enumerate(o)]), 0)

    def test_sharp_curvature_and_reading_error(self):
        for _,o in rankings():
            w = weights(o)
            ker = drift_kernel(w)
            seen = []
            for dd in product((-4,4), repeat=4):
                y = [17,22]
                for c in dd:
                    y.append(c+2*y[-1]-y[-2])
                for errors in product((-5,5), repeat=6):
                    seen.append(abs(residual(o,[a+b for a,b in zip(y,errors)])))
            self.assertEqual(max(seen), radius(o,4,5))
            self.assertEqual(radius(o,4,5),4*sum(map(abs,ker))+10)

    def test_uncertainty_and_strictness(self):
        args = ((895,905), ('.99','.99'), ('.04895','.04895'))
        self.assertEqual(direct(*args,(700,720),(100,100))[2], 'positive')
        self.assertEqual(direct(*args,(730,750),(100,100))[2], 'unresolved')
        self.assertEqual(direct(*args,(760,780),(100,100))[2], 'nonpositive')
        self.assertEqual(direct((1,1),(1,1),(0,0),(1,1),(0,0)),(0,0,'nonpositive'))

    def test_nonaffine_example_exceeds_conditional_radius(self):
        o='HMLLMH'
        e={'L':500,'M':575,'H':600}
        self.assertEqual(residual(o,[e[a] for a in o]),25)
        self.assertEqual(radius(o,4,5,'.005',800),20)
        self.assertEqual(radius('HLMMLH',4,5,'.005',800),26)


if __name__ == '__main__':
    unittest.main()
