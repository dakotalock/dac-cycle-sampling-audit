"""Exact bounded-error checks for the humid TVS measurement design."""

from fractions import Fraction as Q
from itertools import permutations, product


def interval(pair):
    lo, hi = map(Q, pair)
    if lo > hi:
        raise ValueError('interval endpoints must be ordered')
    return lo, hi


def direct(product_kg, retention, downstream_per_kg, operating_kg, other_kg):
    """Sharp net interval for a stated independent box of absolute measurements."""
    box = tuple(map(interval, (product_kg, retention, downstream_per_kg,
                               operating_kg, other_kg)))
    if any(lo < 0 for lo, _ in box) or box[1][1] > 1:
        raise ValueError('inputs must be nonnegative; retention is at most one')
    nets = [m*(r-p)-c-f for m,r,p,c,f in product(*box)]
    lo, hi = min(nets), max(nets)
    return lo, hi, 'positive' if lo > 0 else 'nonpositive' if hi <= 0 else 'unresolved'


def weights(order):
    if sorted(order) != sorted('LLMMHH'):
        raise ValueError('need two readings at each of L, M, H')
    return tuple(Q(1, 2) if u == 'M' else -Q(1, 4) for u in order)


def drift_kernel(w):
    """Map sample weights to coefficients on time-indexed second differences."""
    w = tuple(map(Q, w))
    if len(w) < 3 or sum(w) or sum(i*v for i,v in enumerate(w)):
        raise ValueError('contrast must cancel constant and linear drift')
    return tuple(sum((i-j)*w[i] for i in range(j+1, len(w)))
                 for j in range(1, len(w)-1))


def radius(order, curvature_cap, reading_error, yield_error=0, slope_cap=0):
    """Bound additive confounders on midpoint-minus-secant contrast."""
    k, e, dx, beta = map(Q, (curvature_cap, reading_error, yield_error, slope_cap))
    if min(k,e,dx,beta) < 0:
        raise ValueError('hard bounds must be nonnegative')
    w = weights(order)
    return k*sum(map(abs, drift_kernel(w))) + sum(map(abs,w))*(e+dx*beta)


def residual(order, observed):
    if len(observed) != 6:
        raise ValueError('need all six observations')
    return sum(w*Q(y) for w,y in zip(weights(order),observed))


def rankings():
    return sorted((sum(map(abs, drift_kernel(weights(s)))), s)
                  for p in permutations('HML')
                  for s in (''.join(p+p[::-1]),))


if __name__ == '__main__':
    for factor, order in rankings():
        print(f'{order}: curvature multiplier {factor}, example radius {radius(order,4,5,"0.005",800)} kg')
    for example in ((700,720), (730,750), (760,780)):
        lo, hi, status = direct((895,905), ('.99','.99'), ('.04895','.04895'),
                                example, (100,100))
        print(f'operating kg CO2 {example}: [{float(lo):+.2f}, {float(hi):+.2f}] kg, {status}')
