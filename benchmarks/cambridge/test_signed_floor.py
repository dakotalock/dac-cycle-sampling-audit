from fractions import Fraction as F
from itertools import product
import unittest
from signed_floor import lower_deficit, first_breach, positive_floor_threshold


class SignedFloor(unittest.TestCase):
    def test_convex_hull_and_strictness(self):
        self.assertEqual(lower_deficit(400,40,350,10,10),300)
        self.assertEqual(lower_deficit(400,40,50,10,10),0)
        self.assertEqual(positive_floor_threshold(400,40,10,10),50)
        self.assertIsNone(positive_floor_threshold(100,95,10,10))

    def test_sharp_bounds_against_corners(self):
        for d0,d1,b,e in product((60,400),(40,380),(25,410),(0,10)):
            rs=(F("0.2"),F(".98"))
            vals=[r*x+(1-r)*z-y for r,x,z,y in
                  product(rs,(d0-e,d0+e),(b,b+40),(d1-e,d1+e))]
            self.assertEqual(lower_deficit(d0,d1,b,e,e,rs),min(vals))

    def test_same_calibration_shift_cancels(self):
        for b in range(-20,30,7):
            self.assertEqual(lower_deficit(400+b,40+b,350+b,5,8),
                             lower_deficit(400,40,350,5,8))

    def test_first_breach_does_not_interpolate(self):
        self.assertEqual(first_breach({0:400,2:380,5:330},350,10,8),5)
        self.assertIsNone(first_breach({0:400,2:380,5:340},350,10,8))

    def test_two_window_weights_collapse(self):
        # 2 mixing intervals, common floor. Product retention yields final floor.
        r,s,c,b=F(".9"),F(".7"),F(395),F(350)
        est=s*(r*c+(1-r)*b)+(1-s)*b
        self.assertEqual(lower_deficit(c,40,b,0,0,(r*s,r*s)),est-40)


if __name__=="__main__":
    unittest.main()
