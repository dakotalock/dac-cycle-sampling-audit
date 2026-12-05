import json
from itertools import product
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction as Q

from ledger import Bounds, Cycle, InputError, analyze, run

HERE=Path(__file__).parent


def B(a,b):
    return Bounds(Q(a),None if b is None else Q(b))


def C(i,lo,hi,dl,dh,kind='run'):
    return Cycle(i,kind,B(lo,hi),B(dl,dh),hi is None,dh is None)


class TestLedger(unittest.TestCase):
    def test_synthetic_fixture_is_a_real_distinction(self):
        r=run(HERE/'examples/cartridge.json')
        self.assertEqual(r['actual_lifetime'],B(Q('2.45')/Q('1.02'),Q('3.17')/Q('.98')))
        self.assertEqual(r['actual_decision'],'MEETS YIELD GATE')
        self.assertEqual(r['policy_lifetime'],B(Q('1.62')/Q('1.02'),Q('2.77')/Q('.98')))
        self.assertEqual(r['policy_decision'],'UNRESOLVED')
        self.assertEqual((r['earliest_possible_stop_before_cycle'],r['latest_forced_stop_before_cycle']),(3,5))

    def test_endpoint_enumeration_sharp_shared_reference(self):
        rows=[C(1,'1','1.08','.8','.9'),C(2,'.49','.54','.4','.5'),
              C(3,'.47','.52','.3','.4'),C(4,'.4','.49',0,0,'checkpoint')]
        mass=B('.9','1.1')
        cut=Q('.5')
        got=analyze(rows,mass,False,cut,1)
        outcomes=[]
        def ends(b):return b.lo,b.hi
        for caps in product(*(ends(x.pre) for x in rows)):
            stop=next(i for i,q in enumerate(caps) if q<=cut*caps[0])
            for yields in product(*(ends(x.product) for x in rows)):
                for m in ends(mass):
                    outcomes.append(sum(yields[:stop])/m)
        self.assertEqual(got['policy_lifetime'],B(min(outcomes),max(outcomes)))

    def test_unknown_future_is_not_zero(self):
        r=analyze([C(1,1,1,'.4','.5'),C(2,'.6','.7','.3','.4')],B(1,1),False,Q('.5'),1)
        self.assertEqual(r['actual_lifetime'],B('.7',None))
        self.assertEqual(r['policy_lifetime'],B('.7',None))
        self.assertEqual(r['actual_decision'],'UNRESOLVED')

    def test_can_pass_on_observed_floor_without_extrapolation(self):
        r=analyze([C(1,1,1,1,1)],B(1,1),False,Q('.5'),1)
        self.assertEqual(r['actual_decision'],'MEETS YIELD GATE')
        self.assertEqual(r['policy_decision'],'MEETS YIELD GATE')

    def test_retirement_different_from_policy(self):
        r=analyze([C(1,1,1,'.4','.5')],B(1,1),True,Q('.5'),1)
        self.assertEqual(r['actual_decision'],'BELOW YIELD GATE')
        self.assertEqual(r['policy_decision'],'UNRESOLVED')

    def test_uncapped_missing_product_blocks_upper(self):
        r=analyze([C(1,1,1,0,None),C(2,'.5','.5',0,0,'checkpoint')],B(1,1),True,Q('.5'),1)
        self.assertEqual(r['latest_forced_stop_before_cycle'],2)
        self.assertEqual(r['policy_lifetime'],B(0,None))
        self.assertEqual(r['actual_decision'],'UNRESOLVED')

    def test_missing_capacity_can_be_earliest_not_forced(self):
        rows=[C(1,1,1,1,1),C(2,0,None,1,1),C(3,'.49','.5',0,0,'checkpoint')]
        r=analyze(rows,B(1,1),True,Q('.5'),1)
        self.assertEqual((r['earliest_possible_stop_before_cycle'],r['latest_forced_stop_before_cycle']),(2,3))
        self.assertEqual(r['policy_lifetime'],B(1,2))

    def test_first_reference_not_an_independent_checkpoint(self):
        rows=[C(1,'.1',1,'.1','.1'),C(2,'.25','.3',0,0,'checkpoint')]
        r=analyze(rows,B(1,1),True,Q('.5'),1)
        self.assertEqual(r['earliest_possible_stop_before_cycle'],2)

    def test_rejects_gap_and_partial_pair(self):
        for a,b in [('\n4,run','\n8,run'),('0.74,0.8','0.74,')]:
            with tempfile.TemporaryDirectory() as t:
                t=Path(t)
                shutil.copy(HERE/'examples/cartridge.json',t)
                s=(HERE/'examples/cycles.csv').read_text().replace(a,b)
                (t/'cycles.csv').write_text(s)
                with self.assertRaises(InputError):run(t/'cartridge.json')

    def test_replay_json_and_hash(self):
        r=subprocess.run([sys.executable,str(HERE/'ledger.py'),str(HERE/'examples/cartridge.json'),'--format','json'],
                         capture_output=True,text=True,check=True)
        z=json.loads(r.stdout)
        self.assertEqual(Q(z['actual_prefix']['low']),Q('2.45')/Q('1.02'))
        self.assertEqual(len(z['cycles_csv_sha256']),64)


if __name__=='__main__':
    unittest.main()
