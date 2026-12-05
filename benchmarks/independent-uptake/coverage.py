"""Sharp flux-coverage interval under explicit hard bounds; not a lab fit."""
from fractions import Fraction as F


def bulk_interval(missing, measured_lo, measured_hi, local_lo, local_hi):
    """All quantities except the missing flow fraction share concentration units."""
    f, a, b, l, u = map(F, (missing, measured_lo, measured_hi, local_lo, local_hi))
    if not 0 <= f <= 1 or not l <= a <= b <= u:
        raise ValueError("invalid coverage or concentration bounds")
    return (1-f)*a + f*l, (1-f)*b + f*u


def precision_limit(measured_width, local_width, halfwidth_budget):
    """Largest missing flux fraction meeting the half-width budget, or None."""
    d, w, h = map(F, (measured_width, local_width, halfwidth_budget))
    if not 0 <= d <= w or h < 0:
        raise ValueError("invalid widths or budget")
    if 2*h < d:
        return None
    return F(1) if 2*h >= w else (2*h - d) / (w - d)


if __name__ == '__main__':
    print("Illustration only: observed mean 168 +/- 2 ppm; local bounds [0,400] ppm")
    for missing in ['0', '0.05', '0.10', '0.20']:
        lo, hi = bulk_interval(missing, 166, 170, 0, 400)
        print(f"{float(F(missing)):5.0%} unmeasured: [{float(lo):6.2f}, {float(hi):6.2f}] ppm")
    for w in [0, 4, 20]:
        print(f"measured width {w:2} ppm: max missing = {float(precision_limit(w, 400, '16.8')):.3%}")
