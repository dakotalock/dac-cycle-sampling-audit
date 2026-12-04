import unittest
from pathlib import Path
from reproduce import Curve
from continuous import extrema
from transfer import read_figure, replay

class Tests(unittest.TestCase):
    def test_interior_quadratic_extremum(self):
        blank=Curve([(0,1),(4,1)])
        sorbent=Curve([(0,0),(2,0),(4,1)])
        both,selective=extrema(blank,sorbent,4,4)
        self.assertEqual(both,selective)
        self.assertAlmostEqual(selective[0],-100/3)
        self.assertAlmostEqual(selective[1],0)

    def test_three_transfers(self):
        pdf=Path(__file__).with_name("nist.pdf")
        if not pdf.exists():
            self.skipTest("Obtain original PDF per REPORT.md")
        panels=read_figure(pdf)
        self.assertEqual(set(panels),{"3a","3b","3c"})
        ends=[140,280,430]
        for n,(name,(b,s)) in enumerate(panels.items()):
            end,base,si,di=replay(b,s,60)
            self.assertEqual(end,ends[n])
            ranges=extrema(b,s,end,60)
            for (lo,hi),sample in zip(ranges,(si,di)):
                self.assertLessEqual(lo,min(sample)+1e-8)
                self.assertGreaterEqual(hi,max(sample)-1e-8)
            both,selective=extrema(b,s,end,10)
            self.assertLess(max(map(abs,selective)),1)
            self.assertGreater(max(map(abs,both)),1)
        b,s=panels["3a"]
        self.assertGreater(max(map(abs,extrema(b,s,140,60)[1])),60)
