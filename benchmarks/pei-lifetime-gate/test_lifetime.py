from decimal import Decimal as D
from fractions import Fraction as Q
import unittest
from lifetime import block_cost, economic, endpoint_error_ceiling, min_yield, remaining, witness


class TestLifetime(unittest.TestCase):
    def test_shared_prefix(self):
        a,b=[witness(x) for x in ('.000033','.0001')]
        self.assertEqual(a[:2],b[:2])
        self.assertAlmostEqual(float(a[3]),10606.37,places=2)
        self.assertAlmostEqual(float(b[3]),4408.03,places=2)
        self.assertGreater(a[3],8000)
        self.assertLess(b[3],8000)

    def test_discrete_stop(self):
        self.assertEqual(remaining(D(1),D('.5'),D('.5')),(1,D(1)))
        self.assertEqual(remaining(D(1),D('.3'),D('.5')),(2,D('1.5')))

    def test_no_universal_field_wear_exclusion(self):
        y=Q(3500)
        _,n,_,c=economic(y,block_cost(0))
        self.assertGreaterEqual(n,Q('.8'))
        self.assertAlmostEqual(float(c),87.0588,places=4)
        self.assertGreater(economic(y,block_cost(50))[3],100)

    def test_economic_threshold_and_net_floor(self):
        g=block_cost(50)
        y=min_yield(g)
        self.assertAlmostEqual(float(y),8458.61,places=2)
        self.assertEqual(economic(y,g)[3],100)
        self.assertIsNone(min_yield(100))
        g=Q(0);y=min_yield(g,prior_net=Q('.85'),embodied=500,price=1)
        self.assertEqual(economic(y,g,prior_net=Q('.85'),embodied=500,price=1)[1],Q('.8'))

    def test_equal_hard_error_endpoint_gate(self):
        e=endpoint_error_ceiling('.95','.000033',2000,'pass')
        self.assertTrue(D('.007')<e<D('.008'))
        self.assertIsNone(endpoint_error_ceiling('.93','.000033',2000,'pass'))
        self.assertGreater(endpoint_error_ceiling('.80','.0001',2000,'fail'),D('.01'))


if __name__=='__main__':
    unittest.main()
