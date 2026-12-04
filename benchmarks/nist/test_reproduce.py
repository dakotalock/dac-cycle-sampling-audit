import unittest
from pathlib import Path
from reproduce import Curve, paths, AS_MOL_KG

class Check(unittest.TestCase):
    def test_linear_and_clipped_integral(self):
        c=Curve([(0,0),(1,2),(3,4)])
        self.assertEqual(c.integral(0.5,2),3.25)
        with self.assertRaises(ValueError):
            c(4)
    def test_figure(self):
        pdf=Path(__file__).with_name("nist.pdf")
        if not pdf.exists():
            self.skipTest("Obtain NIST PDF from the URL in REPORT.md")
        b,s=map(Curve,paths(pdf))
        area=b.integral(0,750)-s.integral(0,750)
        self.assertAlmostEqual(area,387.465981,places=4)
        self.assertAlmostEqual(area*AS_MOL_KG,0.228390264,places=7)
        dense,sparse=[],[]
        for phase in range(60):
            v=s.approximate(0,750,60,phase)
            dense.append((b.integral(0,750)-v)*AS_MOL_KG)
            sparse.append((b.approximate(0,750,60,phase)-v)*AS_MOL_KG)
        self.assertGreater(min(dense),.227)
        self.assertLess(min(sparse),.213)
