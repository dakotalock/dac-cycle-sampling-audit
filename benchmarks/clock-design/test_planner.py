import json
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
import random
import unittest
from planner import Case, coverage, solve, verify_certificate

def independent(case,times):
    lo,hi=case.offset
    for _,a,b,k in case.windows:
        # Independent representation: check all boundaries and the open-cell midpoints.
        cuts=sorted({lo,hi}|{u for t in times for u in (t-a,t-b) if lo<=u<=hi})
        checks=cuts+[(x+y)/2 for x,y in zip(cuts,cuts[1:])]
        if any(sum(a+z<=t<b+z for t in times)<k for z in checks):
            return False
    return True

class PlanTest(unittest.TestCase):
    def test_example_endpoint_trap_and_optimum(self):
        data=json.loads(Path(__file__).with_name("example.json").read_text())
        c=Case.parse(data)
        for z in (-2,2):
            point=Case.parse({**data,"offset":[z,z]})
            self.assertTrue(independent(point,c.existing))
        self.assertFalse(independent(c,c.existing))
        ans=solve(c)
        self.assertEqual(ans["cost"],10)
        self.assertTrue(independent(c,c.existing+tuple(map(F,ans["selected_times"]))))
        self.assertEqual(verify_certificate(c,ans["selected_binary"],ans["dual_arc_flows"]),10)
        with self.assertRaises(ValueError):
            verify_certificate(c,ans["selected_binary"],[0]*len(ans["dual_arc_flows"]))

    def test_half_open_ties(self):
        base=dict(offset=[0,0],existing=[0,1],candidates=[],
                  windows=[dict(label="window",start=0,stop=1,need=2)])
        c=Case.parse(base)
        x=solve(c)
        self.assertEqual(x["witness"]["already"],1)
        self.assertEqual(x["witness"]["offset"],"0")
        base["windows"][0]["need"]=1
        self.assertEqual(solve(Case.parse(base))["cost"],0)

    def test_intermediate_phases_including_open_cell(self):
        x=Case.parse(dict(offset=[0,1],existing=[0,2],candidates=[],
                          windows=[dict(label="w",start=0,stop=2,need=1)]))
        self.assertTrue(independent(x,x.existing))
        self.assertEqual(coverage(x,x.existing)[0]["minimum_count"],1)

    def test_against_exhaustive_subsets(self):
        rng=random.Random(401)
        worked=0
        for _ in range(180):
            ts=sorted(rng.sample(range(-7,23),rng.randrange(2,10)))
            ex=ts[::4]
            cs=[dict(time=t,cost=rng.randrange(0,8)) for t in ts if t not in ex]
            ws=[]
            for j in range(rng.randrange(1,4)):
                a=rng.randrange(-5,15)
                ws.append(dict(label=str(j),start=a,stop=a+rng.randrange(1,11),need=rng.randrange(0,4)))
            c=Case.parse(dict(offset=[rng.randrange(-3,1),rng.randrange(0,4)],
                              existing=ex,candidates=cs,windows=ws))
            ans=solve(c)
            options=[]
            for k in range(len(cs)+1):
                for r in combinations(c.offers,k):
                    if independent(c,c.existing+tuple(t for t,_ in r)):
                        options.append(sum(w for _,w in r))
            if not options:
                self.assertEqual(ans["status"],"impossible_with_available_times")
            else:
                worked+=1
                self.assertEqual(ans["cost"],min(options))
                self.assertTrue(independent(c,c.existing+tuple(map(F,ans["selected_times"]))))
        self.assertGreater(worked,20)
