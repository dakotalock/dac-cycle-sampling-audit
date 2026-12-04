from pathlib import Path
import unittest
from replay import area, phase_errors, read_trace

class TestReplay(unittest.TestCase):
    def test_fixed_reference_shift_is_duration_times_shift(self):
        r=[(0,390,390),(.1,320,320),(.23,130,130)]
        self.assertAlmostEqual(area(r,1,410,range(3))-area(r,1,400,range(3)),2.3)

    def test_linear_trace_invariant_under_all_phases(self):
        r=[(i/5,i,i) for i in range(11)]
        for step in (1,2,3,7,20):
            _, errors=phase_errors(r,1,40,step)
            self.assertEqual(len(errors),step)
            self.assertTrue(all(abs(e)<1e-10 for e in errors))

    def test_workbook_replay(self):
        p=Path(__file__).parent/"Fig 2a.xlsx"
        if not p.is_file():
            self.skipTest("Extract the pinned source workbook to test this case")
        rows=read_trace(p)
        self.assertEqual(len(rows),7560)
        for c,expected,coarse in [(1,5117.916035,.947465),(2,5474.316540,.559697)]:
            base,errors=phase_errors(rows,c,400,60)
            self.assertAlmostEqual(base,expected,places=5)
            self.assertAlmostEqual(max(map(abs,errors)),coarse,places=5)

if __name__=="__main__":
    unittest.main()
