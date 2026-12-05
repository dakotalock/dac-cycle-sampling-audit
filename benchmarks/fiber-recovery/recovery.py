"""Gas-accounted loss split from a published recovery/closure summary."""
from fractions import Fraction as Q


def worst_split(recovery_ceiling, closure_floor, relative_stress=0):
    """Lower fraction of the feed-to-release gap missed before uptake.

    True F, A, R may vary independently +/- e relative to source-derived
    amounts. Bounds are valid only for physical stage balances F >= A >= R.
    The inputs are scenario bounds, not confidence levels.
    """
    r, q, e = map(Q, (recovery_ceiling, closure_floor, relative_stress))
    if not 0 < r < q <= 1 or not 0 <= e < 1:
        raise ValueError("require 0 < recovery < closure <= 1 and 0 <= stress < 1")
    f_low = 1-e
    r_low = r*(1-e)
    a_high = r/q*(1+e)
    return max(Q(0), (f_low-a_high)/(f_low-r_low))


def stress_at_tie(recovery_ceiling, closure_floor):
    """Symmetric relative error at which the two gaps can tie."""
    r, q = map(Q, (recovery_ceiling, closure_floor))
    if worst_split(r, q) < Q(1, 2):
        raise ValueError("capture is not already the dominant gap")
    a = r/q
    return (1+r-2*a)/(1+r+2*a)


def perfect_release_extra_minutes(cycle_minutes, closure_floor):
    """Maximum time headroom if extra heat changes only release of this uptake."""
    t, q = map(Q, (cycle_minutes, closure_floor))
    if not 0 < q <= 1 or t <= 0:
        raise ValueError("require positive cycle duration and closure in (0,1]")
    return t*(1/q-1)


if __name__ == '__main__':
    r, q = Q('0.685'), Q('0.975')
    print('Conservative display rounding: final R/F <= 68.5%, R/A >= 97.5%')
    print(f'Maximum apparent regeneration shortfall: {100*float(r*(1/q-1)):.3f} feed percentage points')
    print('Independent relative-stress sensitivity (not metrological uncertainties):')
    for e in ('0', '0.02', '0.05', '0.10'):
        print(f'  {float(e):.0%}: at least {float(worst_split(r,q,e)):.3%} of the gap is before uptake')
    tie = stress_at_tie(r, q)
    print(f'Adversarial tie stress: {float(tie):.3%} per amount')
    print(f'Perfect-release productivity headroom: {float(perfect_release_extra_minutes(48,q)):.3f} min')
