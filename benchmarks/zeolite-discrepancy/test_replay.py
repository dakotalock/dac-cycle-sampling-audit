import csv
from fractions import Fraction as F
from itertools import combinations_with_replacement
import unittest
from replay import HERE, RATE, area, flow_window, interp, min_monotone_radius, trapezoids


class Diagnostic(unittest.TestCase):
    def test_grid_exhaustion_between_samples(self):
        # Pieces at half-unit resolution: extrema use jumps at sample limits.
        nodes=[(0,F(".25")),(1,F(".5")),(2,F(".75"))]
        radius=F(".25")
        path=[]
        for s in combinations_with_replacement(range(5),5):
            x=list(map(lambda v:F(v,4),s))
            if all(abs(x[k]-n[1])<=radius for k,n in zip((0,2,4),nodes)):
                path += [((1-x[1])+(1-x[3]),x[-1])]
        lo,hi,last=area(nodes,radius)
        self.assertEqual((lo,hi,last),(min(q for q,_ in path),
                                       max(q for q,_ in path),min(z for _,z in path)))

    def test_missing_start_can_hide_all_or_no_uptake(self):
        lo,hi,end=area([(15,F(".25"))],F(".25"))
        self.assertEqual((lo,hi,end),(F("7.5"),15,0))

    def test_incompatible_monotone_trace(self):
        a=[(1,F(".75")),(2,F(".25"))]
        self.assertIsNone(area(a,F(".24")))
        self.assertEqual(min_monotone_radius([y for _,y in a]),F(".25"))
        self.assertIsNotNone(area(a,F(".25")))

    def test_interpolation_and_no_extrapolation(self):
        p=[(1,2),(3,5)]
        self.assertEqual(interp(p,F(2)),F("3.5"))
        self.assertIsNone(interp(p,F(4)))
        self.assertEqual(trapezoids([(0,0),(2,1)]),1)

    def test_source_results_leave_no_common_scale(self):
        with (HERE/"results.csv").open() as f:
            z,a,t=list(csv.DictReader(f))
        self.assertLess(F(z["all_inlet_mmol_g"]),F(z["pure_400ppm_mmol_g"]))
        self.assertGreater(F(a["lo_mmol_g_at_10ppm"]),F(a["pure_400ppm_mmol_g"]))
        self.assertGreater(F(z["min_common_flow_scale"]),F(a["max_common_flow_scale"]))
        self.assertGreater(F(z["min_tail_hours_if_nondecreasing_at_nominal_flow"]),280)
        self.assertFalse(t["pure_400ppm_mmol_g"])
        self.assertEqual(flow_window(2,1,4),(F(".5"),F(2)))


if __name__=="__main__":
    unittest.main()
