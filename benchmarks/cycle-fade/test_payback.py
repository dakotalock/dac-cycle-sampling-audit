from fractions import Fraction as F
from itertools import product
import unittest
from payback import cumulative_advantage, cost_as_mg, load, net_interval


class Replay(unittest.TestCase):
    def test_plot_band_exact_corners(self):
        h=[F(".7"),F(".5")]
        d=[F(".6"),F(".6")]
        band=list(cumulative_advantage(h,d,F(".02"),F(".01")))[-1]
        corners=[sum(h)+sum(h_off)-sum(d)-sum(d_off)+sum(b)
                 for h_off in product((F("-.02"),F(".02")),repeat=2)
                 for d_off in product((F("-.02"),F(".02")),repeat=2)
                 for b in product((F(0),F(".01")),repeat=2)]
        self.assertEqual(band[1:],(min(corners),max(corners)))

    def test_source_not_monotone_and_contrast_reverses(self):
        q=load()
        self.assertGreater(q["humid"][4],q["humid"][0])
        a=list(cumulative_advantage(q["humid"],q["dry"]))
        self.assertGreater(a[11][1],0)
        self.assertEqual(next(i for i,x in enumerate(a,1) if x[0]<0),15)
        self.assertEqual(next(i for i,x in enumerate(a,1) if x[2]<0),17)
        self.assertEqual(a[-1][0],F("-2.9296"))

    def test_blank_error_threshold(self):
        q=load()
        nominal=list(cumulative_advantage(q["humid"],q["dry"]))[-1][0]
        self.assertTrue(F(".107") < cost_as_mg(-nominal/30) < F(".108"))
        self.assertLess(list(cumulative_advantage(q["humid"],q["dry"],humid_correction=F(".07")))[-1][2],0)
        self.assertGreater(list(cumulative_advantage(q["humid"],q["dry"],humid_correction=F(".10")))[-1][2],0)

    def test_hypothetical_ledgers_opposite(self):
        q=load()
        self.assertGreater(net_interval(q["dry"],30,1,F(".45"),6)[0],0)
        self.assertLess(net_interval(q["humid"],30,1,F(".45"),6)[1],0)
        with self.assertRaises(ValueError):
            net_interval(q["dry"],31,1,F(".45"),6)


if __name__=="__main__":
    unittest.main()
