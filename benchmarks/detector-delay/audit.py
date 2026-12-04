"""Exact finite-window ranking over all supported normalized delay laws."""
from bisect import bisect_right
from fractions import Fraction as Q
from itertools import combinations, product
from pathlib import Path
import json
import sys


def solve_square(matrix, rhs):
    n = len(rhs)
    rows = [list(map(Q, a))+[Q(b)] for a, b in zip(matrix, rhs)]
    for i in range(n):
        j = next((j for j in range(i, n) if rows[j][i]), None)
        if j is None:
            return None
        rows[i], rows[j] = rows[j], rows[i]
        p = rows[i][i]
        rows[i] = [v/p for v in rows[i]]
        for j in range(n):
            if j != i and (p := rows[j][i]):
                rows[j] = [a-p*b for a, b in zip(rows[j], rows[i])]
    return tuple(r[-1] for r in rows)


class Exposure:
    """Known normalized cumulative input profile and integration end."""
    def __init__(self, record):
        self.stop = Q(record['stop'])
        points = [(Q(t), Q(v)) for t, v in record['profile']]
        self.x, self.v = list(zip(*points))
        if (len(points) < 2 or self.x[0] < 0 or self.stop < 0
                or self.v[0] != 0 or self.v[-1] != 1
                or any(a >= b for a, b in zip(self.x, self.x[1:]))
                or any(a > b for a, b in zip(self.v, self.v[1:]))):
            raise ValueError('profile must be continuous monotone 0 to 1 at increasing nonnegative times')

    def fraction(self, delay):
        x = self.stop-delay
        i = bisect_right(self.x, x)-1
        if i < 0:
            return Q(0)
        if i == len(self.x)-1:
            return Q(1)
        return self.v[i]+(x-self.x[i])*(self.v[i+1]-self.v[i])/(self.x[i+1]-self.x[i])


def vertices(rows, bands):
    """Enumerate all vertices of the weight simplex intersected by moment bands."""
    n = len(rows[0])
    for k in range(1, min(n, len(bands)+1)+1):
        for support in combinations(range(n), k):
            for selected in combinations(range(len(bands)), k-1):
                for limits in product(*(tuple(dict.fromkeys(bands[i])) for i in selected)):
                    mat = [[Q(1)]*k]+[[rows[i][j] for j in support] for i in selected]
                    w = solve_square(mat, (Q(1),)+limits)
                    if w is None or min(w) <= 0:
                        continue
                    if all(lo <= sum(r[j]*v for j, v in zip(support, w)) <= hi
                           for r, (lo, hi) in zip(rows, bands)):
                        yield support, w


def audit(spec):
    d = Q(spec['max_delay'])
    inputs = spec['calibrations']
    if d < 0 or not 1 <= len(inputs) <= 3:
        raise ValueError('require a nonnegative delay cap and one to three calibrations')
    tests = [Exposure(c) for c in inputs]
    bands = [tuple(map(Q, c['fraction_band'])) for c in inputs]
    if any(not 0 <= a <= b <= 1 for a, b in bands):
        raise ValueError('calibration bands must lie in [0,1]')
    a, b = (Exposure(spec[k]) for k in ('a','b'))
    ma, mb = (Q(spec[k]['observed']) for k in ('a','b'))
    if min(ma, mb) <= 0:
        raise ValueError('require both observed areas positive')
    knots = sorted({Q(0), d}|{f.stop-t for f in tests+[a,b]
                             for t in f.x if 0 < f.stop-t < d})
    rows = [[c.fraction(x) for x in knots] for c in tests]
    ra, rb = [[f.fraction(x) for x in knots] for f in (a,b)]
    summary = {}
    for js, w in vertices(rows, bands):
        ga, gb = (sum(v*r[j] for j, v in zip(js,w)) for r in (ra,rb))
        values = {'fraction_a':ga, 'fraction_b':gb, 'a_minus_b_score':ma*gb-mb*ga}
        witness = [[knots[j],v] for j,v in zip(js,w)]
        for key, val in values.items():
            record = [val, witness]
            if key not in summary:
                summary[key] = [record, record]
            if val < summary[key][0][0]:
                summary[key][0] = record
            if val > summary[key][1][0]:
                summary[key][1] = record
    if not summary:
        return {'status':'calibration_infeasible','knots':knots}
    if any(summary[k][0][0] == 0 for k in ('fraction_a','fraction_b')):
        return {'status':'positive_recovery_not_certified','knots':knots,'bounds':summary}
    lo, hi = (p[0] for p in summary['a_minus_b_score'])
    status = ('a_strictly_higher' if lo > 0 else 'b_strictly_higher' if hi < 0
              else 'both_rankings_possible' if lo < 0 < hi
              else 'all_ties' if lo == hi == 0 else 'one_ranking_or_tie')
    return {'status':status,'knots':knots,'bounds':summary,
            'mass_a':[ma/p[0] for p in reversed(summary['fraction_a'])],
            'mass_b':[mb/p[0] for p in reversed(summary['fraction_b'])]}


if __name__ == '__main__':
    specs = json.loads(Path(sys.argv[1]).read_text())
    print(json.dumps({name:audit(spec) for name,spec in specs.items()},
                     indent=2, default=str))
