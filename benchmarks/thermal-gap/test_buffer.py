from fractions import Fraction as Q
from itertools import product
import unittest
from buffer import construct, min_buffer, lossy_buffer, load, oracle, causal, requirements


class TestBuffer(unittest.TestCase):
    def test_equal_histogram(self):
        self.assertEqual(min_buffer([2,0]*4,[1]*8)[0],1)
        self.assertEqual(min_buffer([2]*4+[0]*4,[1]*8)[0],4)

    def test_wrapping_deficit(self):
        self.assertEqual(min_buffer([0,4,0,0],[1,1,1,1]),(3,2,3))

    def test_shortage_and_loss(self):
        self.assertIsNone(min_buffer([0,1],[1,1]))
        self.assertIsNone(lossy_buffer([2,0],[1,1],Q('.9')))
        self.assertEqual(lossy_buffer([Q('2.2'),0],[1,1],Q('.9')),Q(10,9))
        self.assertEqual(lossy_buffer([1,1],[1,1],Q('.9')),0)

    def test_fast_matches_exhaustive_and_construction(self):
        for s in product(range(3),repeat=4):
            for d in product(range(2),repeat=4):
                r=min_buffer(s,d)
                if sum(s)<sum(d):
                    self.assertIsNone(r)
                    continue
                g=[b-a for a,b in zip(s,d)]*2
                self.assertEqual(r[0],max(sum(g[i:i+n]) for n in range(5) for i in range(4)))
                x=construct(s,d)
                self.assertEqual(x[0],x[-1])
                self.assertEqual(max(x),r[0])
                for i in range(4):
                    self.assertGreaterEqual(x[i]+s[i]-d[i],x[i+1])

    def test_causal_can_start_without_future_value(self):
        s=[0]*24
        s[10]=3
        t=s.copy();t[11]=4
        self.assertEqual(causal(s,[10,11,12],3),causal(t,[10,11,12],3))
        self.assertEqual(sum(requirements((10,),[3,3])),6)

    def test_data_and_oracle_cut(self):
        keys,h=load()
        self.assertEqual(len(keys),336)
        s=[int(x*3) for x in h[:168]]
        self.assertEqual(oracle(s,[10,11,12,13,14],(2500,2500))[0],3579)


if __name__=='__main__':
    unittest.main()
