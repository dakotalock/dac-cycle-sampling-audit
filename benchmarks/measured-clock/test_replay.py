from fractions import Fraction as Q
from itertools import combinations
import json
import os
from pathlib import Path
import random
import unittest

from replay import affine_fit,anchor_errors,main,rate_conflict

HERE=Path(__file__).parent


class ClockReplayTests(unittest.TestCase):
    def test_exact_affine_against_all_secants(self):
        rng=random.Random(82)
        for _ in range(180):
            pts=[(t,rng.randint(-14,14)) for t in sorted(rng.sample(range(-11,30),rng.randint(2,10)))]
            a,c,d=affine_fit(pts)
            secants={Q(v-y,s-t) for (t,y),(s,v) in combinations(pts,2)}
            def radius(s):
                u=[y-s*t for t,y in pts]
                return (max(u)-min(u))/2
            self.assertEqual(a,min(map(radius,secants)))
            self.assertEqual(a,max(abs(y-c*t-d) for t,y in pts))

    def test_rate_witnesses_and_exact_boundary(self):
        rng=random.Random(501)
        for _ in range(180):
            pts=list(enumerate(rng.choices(range(-6,7),k=12)))
            e=Q(rng.randint(0,4),2); rate=Q(rng.randint(0,8),3)
            witness=rate_conflict(pts,rate,e)
            self.assertEqual(witness is not None,any(
                abs(v-y)>rate*(s-t)+2*e for (t,y),(s,v) in combinations(pts,2)))
            if witness is not None:
                a,b=witness
                self.assertGreater(abs(pts[b][1]-pts[a][1]),rate*(b-a)+2*e)
        self.assertIsNone(rate_conflict([(0,0),(1,3)],1,1))

    def test_anchor_replay_keeps_middle_and_only_scores_holdouts(self):
        trace=[(0,0),(1,1),(2,0),(3,-1),(4,0)]
        self.assertEqual(anchor_errors(trace,[0,2,4]),(1,3))
        self.assertEqual(anchor_errors(trace,[0,1,4]),(Q(4,3),3))

    @unittest.skipUnless(os.getenv('CLOCK_RANGE'),'set CLOCK_RANGE to replay the public archive range')
    def test_source_replay(self):
        report=main(Path(os.environ['CLOCK_RANGE']))
        self.assertEqual(json.loads(json.dumps(report)),
                         json.loads((HERE/'results.json').read_text()))


if __name__=='__main__':
    unittest.main()
