import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction as F
from pathlib import Path

from compare import CO2_KG_PER_STD_ML, I, InputError, compare, decide, markdown

HERE=Path(__file__).parent


class TestCompare(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.dir=Path(temp.name)
        for p in (HERE/'examples').glob('*'):
            if p.is_file():
                shutil.copy(p,self.dir)
        self.p=self.dir/'pair.json'

    def edit(self, name, a, b):
        x=self.dir/name
        text=x.read_text()
        self.assertIn(a,text)
        x.write_text(text.replace(a,b))

    def test_nominal_and_independent_mass_calculation(self):
        self.assertAlmostEqual(float(CO2_KG_PER_STD_ML)*10**6, 1.96348, places=4)
        r=compare(self.p)
        self.assertEqual(r['outcome'],'ADVANCE CANDIDATE')
        # Hand check: 10 min × 99 std mL/min × .956 × ideal-gas CO2 density.
        self.assertAlmostEqual(float(r['baseline']['co2_qualified_kg'].lo),0.00185832,places=7)
        self.assertEqual(r['baseline']['electric_kwh'],I(F('.00215'),F('.00229')))
        self.assertEqual(r['candidate']['heat_kwh_th'],I(F('.005'),F('.0052')))
        self.assertIn('SYNTHETIC DEMO',markdown(r))
        self.assertEqual(len(r['candidate']['inputs']),2)

    def test_out_of_spec_bins_excluded(self):
        self.edit('candidate-gas.csv','95.5,96.0,95.1,96.2','92.5,93.0,92.1,93.2')
        r=compare(self.p)
        self.assertGreater(r['candidate']['co2_total_kg'].lo,0)
        self.assertEqual(r['candidate']['co2_qualified_kg'].hi,0)
        self.assertIsNone(r['candidate']['heat_kwh_kg'])
        self.assertEqual(r['outcome'],'KEEP BASELINE')

    def test_points_do_not_prove_all_time_purity(self):
        self.edit('candidate-gas.csv','95.1,96.2','94.1,96.2')
        r=compare(self.p)
        self.assertEqual(r['candidate']['bins_uncertain'],2)
        self.assertEqual(r['candidate']['co2_qualified_kg'].lo,0)
        self.assertEqual(r['outcome'],'MEASURE AGAIN')
        self.assertIn('within-bin',r['reasons'][0])

    def test_zero_uplift_not_a_strict_win(self):
        r=compare(self.p)
        b=r['baseline']
        self.assertEqual(decide(b,b,F(1))[0],'MEASURE AGAIN')

    def test_tighten_ambiguous_data(self):
        self.edit('candidate-utility.csv','0.005,0.0052','0.005,0.0074')
        r=compare(self.p)
        self.assertEqual(r['outcome'],'MEASURE AGAIN')
        self.assertGreater(r['candidate_qualified_mass_floor_kg'],r['candidate']['co2_qualified_kg'].lo)

    def test_veto_utility_trade_off(self):
        self.edit('candidate-utility.csv','0.005,0.0052','0.01,0.011')
        self.assertEqual(compare(self.p)['outcome'],'KEEP BASELINE')

    def test_gap_rejects_with_cli_no_report(self):
        self.edit('candidate-utility.csv','T02:08:00Z','T02:07:00Z')
        t=subprocess.run([sys.executable,str(HERE/'compare.py'),str(self.p)],capture_output=True,text=True)
        self.assertEqual(t.returncode,2)
        self.assertIn('incomplete block',t.stderr)
        self.assertFalse(t.stdout)

    def test_overlap_not_double_counted(self):
        self.edit('candidate-gas.csv','T02:04:00Z,2026-01-01T02:08:00Z','T02:03:59Z,2026-01-01T02:08:00Z')
        with self.assertRaisesRegex(InputError,'overlap'):
            compare(self.p)

    def test_rejects_inconsistent_purity(self):
        self.edit('candidate-gas.csv','95.1,96.2','98.1,98.2')
        with self.assertRaisesRegex(InputError,'contradicts'):
            compare(self.p)

    def test_lab_label_requires_attestation(self):
        self.edit('pair.json','"synthetic"','"lab"')
        with self.assertRaisesRegex(InputError,'attested'):
            compare(self.p)

    def test_timezone_offsets_align_without_resampling(self):
        self.edit('candidate-utility.csv','T02:00:00Z,2026-01-01T02:08:00Z',
                  'T03:00:00+01:00,2026-01-01T03:08:00+01:00')
        self.assertEqual(compare(self.p)['outcome'],'ADVANCE CANDIDATE')

    def test_json_report_exact_rationals(self):
        t=subprocess.run([sys.executable,str(HERE/'compare.py'),str(self.p),'--format','json'],
                         capture_output=True,text=True,check=True)
        self.assertGreater(F(json.loads(t.stdout)['baseline']['co2_qualified_kg']['low']),0)


if __name__=='__main__':
    unittest.main()
