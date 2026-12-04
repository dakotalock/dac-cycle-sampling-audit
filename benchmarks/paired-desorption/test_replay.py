import json
import os
from pathlib import Path
import unittest

from replay import crossing, interp, main, summarize

HERE = Path(__file__).parent


class Tests(unittest.TestCase):
    def test_interp_and_crossing(self):
        self.assertEqual(interp([(0,0),(4,8)],2),4)
        self.assertEqual(interp([(0,0),(4,8)],4),8)
        self.assertEqual(crossing([(0,-1),(3,2),(5,4)],1),2)

    def test_baseline_sensitivity_on_flat_example(self):
        a=summarize([(0,5),(200,5)],[(0,100),(200,90)],10,200,2)
        self.assertAlmostEqual(a['gas_area_ppm_min'],570)
        self.assertAlmostEqual(a['gas_minus_mass_quantile_min'][1],0)
        self.assertEqual(a['max_mass_gain_above_start_pp'],0)

    def test_cross_temperature_contrast_and_cold_nonmonotonic_mass(self):
        r=json.loads((HERE/'results.json').read_text())
        for k in ('PEI50','TEPA50'):
            cold=r['S7b_'+k]['sensitivity']
            warm=r['S5b_'+k]['sensitivity']
            self.assertGreater(cold['T50_gap_min'][0],warm['T50_gap_min'][1]+10)
            self.assertGreater(cold['mass_gain_pp'][0],0.55)
            self.assertEqual(warm['mass_gain_pp'],[0,0])
        self.assertGreater(r['S7b_TEPA50']['nominal']['gas_minus_mass_quantile_min'][0]
                           -r['S7b_TEPA50']['nominal']['gas_minus_mass_quantile_min'][2],45)

    @unittest.skipUnless(os.getenv('SUPPORT_PDF'),'set SUPPORT_PDF for original-figure replay')
    def test_full_replay(self):
        r=main(Path(os.environ['SUPPORT_PDF']))
        self.assertEqual(r,json.loads((HERE/'results.json').read_text()))


if __name__=='__main__':
    unittest.main()
