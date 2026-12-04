"""Sharp timing-budget frontier for the shared-detector forward model."""
from fractions import Fraction as Q
from pathlib import Path
import json
import sys

from audit import Exposure, vertices


def clip(poly, row):
    """Intersect a closed convex polygon with c-p*x-q*y >= 0."""
    c,p,q = row
    out = []
    for a,b in zip(poly, poly[1:]+poly[:1]):
        sa,sb = (c-p*x-q*y for x,y in (a,b))
        if sa >= 0 and a not in out:
            out.append(a)
        if sa*sb < 0:
            t = sa/(sa-sb)
            v = tuple(x+t*(y-x) for x,y in zip(a,b))
            if v not in out:
                out.append(v)
    return out


def shape_budget(spec, envelopes):
    d = Q(spec['max_delay'])
    inputs = spec['calibrations']
    if d < 0 or not 1 <= len(inputs) <= 3:
        raise ValueError('require nonnegative max_delay and one to three calibrations')
    bands = [tuple(map(Q,c['fraction_band'])) for c in inputs]
    if any(not 0 <= lo <= hi <= 1 for lo,hi in bands):
        raise ValueError('expected fraction bands inside [0,1]')
    cal = [Exposure(c) for c in inputs]
    nominal, early, late = {}, {}, {}
    for k in ('a','b'):
        stop = spec[k]['stop']
        nominal[k] = Exposure(spec[k])
        early[k],late[k] = (Exposure(dict(stop=stop,profile=envelopes[k][end]))
                             for end in ('early','late'))
        union = set(nominal[k].x+early[k].x+late[k].x)
        if any(not late[k].fraction(Q(stop)-t) <= nominal[k].fraction(Q(stop)-t)
                   <= early[k].fraction(Q(stop)-t) for t in union):
            raise ValueError('nominal CDF must lie inside its shape envelopes')
    ma,mb = (Q(spec[k]['observed']) for k in ('a','b'))
    if min(ma,mb) <= 0:
        raise ValueError('observed area must be positive')
    knots = sorted({Q(0),d}|{f.stop-t for f in cal+list(nominal.values())
                   +list(early.values())+list(late.values()) for t in f.x if 0<f.stop-t<d})

    def avg(f, support, w):
        return sum(f.fraction(knots[j])*v for j,v in zip(support,w))

    planes = {}
    for support,w in vertices([[f.fraction(x) for x in knots] for f in cal],bands):
        law = [[knots[j],v] for j,v in zip(support,w)]
        a,b = (avg(nominal[k],support,w) for k in ('a','b'))
        al,bl = (avg(late[k],support,w) for k in ('a','b'))
        ae = avg(early['a'],support,w)
        if min(al,bl) <= 0:
            return {'status':'positive_recovery_not_certified_for_full_box',
                    'witness':law}
        planes.setdefault((ma*b-mb*a,mb*(ae-a),ma*(b-bl)),law)
    if not planes:
        return {'status':'calibration_infeasible'}
    poly = [(Q(0),Q(0)),(Q(1),Q(0)),(Q(1),Q(1)),(Q(0),Q(1))]
    for plane in planes:
        poly = clip(poly, plane)

    def frontier(u,v):
        if min(c for c,p,q in planes) <= 0:
            return {'status':'strict_ranking_not_certified_at_zero'}
        hits = [(c/(p*u+q*v), (c,p,q)) for c,p,q in planes if p*u+q*v > 0]
        if not hits or min(hits)[0] > 1:
            return {'status':'strict_through_unit_budget'}
        radius, key = min(hits)
        return {'status':'tie_at_first_boundary','radius':radius,
                'plane':key,'delay_law':planes[key]}

    return {'status':'exact','closure_of_nonnegative_region':poly,
            'nominal_min_score':min(c for c,p,q in planes),
            'equal_budgets':frontier(1,1), 'a_only':frontier(1,0),
            'b_only':frontier(0,1),
            'active_planes':[{'plane':plane,'delay_law':law} for plane,law in sorted(planes.items())
                if any(plane[0]-plane[1]*x-plane[2]*y == 0 for x,y in poly)]}


if __name__ == '__main__':
    baseline = json.loads(Path(__file__).with_name('examples.json').read_text())
    cases = json.loads(Path(sys.argv[1]).read_text())
    print(json.dumps({key:shape_budget(baseline[key], env) for key,env in cases.items()},
                     indent=2, default=str))
