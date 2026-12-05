"""Sharp finite-grid bounds on qualifying product and a one-assay decision screen."""
from dataclasses import dataclass, replace
from fractions import Fraction
from itertools import product
from math import ceil


@dataclass(frozen=True)
class Batch:
    volume: int
    lo: int
    hi: int


def qualified_bounds(batches, pooled, purity=Fraction(95, 100)):
    """Return sharp (min, max), or None if no realization is feasible."""
    if not batches or not 0 < purity <= 1 or not 0 <= pooled[0] <= pooled[1]:
        raise ValueError("invalid pooled interval, purity, or empty batch list")
    runs = []
    for b in batches:
        if not 0 <= b.lo <= b.hi <= b.volume or b.volume == 0:
            raise ValueError("invalid positive-volume batch or CO2 interval")
        t = ceil(purity * b.volume)
        runs.append([(a, z, qualified) for a, z, qualified in
                     ((b.lo, min(t-1, b.hi), False),
                      (max(t, b.lo), b.hi, True)) if a <= z])
    lo, hi = pooled
    extrema = []
    for blocks in product(*runs):
        qlo = sum(a for a, _, p in blocks if p)
        qhi = sum(z for _, z, p in blocks if p)
        flo = sum(a for a, _, p in blocks if not p)
        fhi = sum(z for _, z, p in blocks if not p)
        lower, upper = max(qlo, lo-fhi), min(qhi, hi-flo)
        if lower <= upper:
            extrema.append((lower, upper))
    if extrema:
        return min(a for a, _ in extrema), max(z for _, z in extrema)
    return None


def verdict(bounds, required):
    if bounds is None:
        return "inconsistent"
    a, z = bounds
    return "advance" if a >= required else "keep baseline" if z < required else "unresolved"


def one_assay(batches, pooled, required, i, error=0):
    """Count feasible integer display outcomes, not posterior probabilities."""
    if not 0 <= i < len(batches) or error < 0:
        raise ValueError("invalid assay site or error")
    b = batches[i]
    outcomes = dict.fromkeys(("advance", "keep baseline", "unresolved"), 0)
    for reading in range(max(0, b.lo-error), min(b.volume, b.hi+error)+1):
        changed = list(batches)
        changed[i] = replace(b, lo=max(b.lo, reading-error), hi=min(b.hi, reading+error))
        label = verdict(qualified_bounds(changed, pooled), required)
        if label != "inconsistent":
            outcomes[label] += 1
    return outcomes


# Volumes are scaled from the five nominal VPD Fig. 3d endpoints.
# CO2 intervals, pool bounds, assay errors and heat comparisons are synthetic.
BATCHES = [Batch(158, 151, 156), Batch(160, 152, 157), Batch(165, 155, 160),
           Batch(155, 148, 153), Batch(161, 153, 158)]
POOLED = (770, 775)
REQUIRED = 700


def main():
    for name, batches, pool in [
        ("primary", BATCHES, POOLED),
        ("pool exact at 771", BATCHES, (771, 771)),
        ("slightly wider fourth-batch range",
         [*BATCHES[:3], replace(BATCHES[3], lo=146), BATCHES[4]], POOLED),
        ("no pooled measurement", BATCHES, (0, sum(x.volume for x in BATCHES))),
    ]:
        print(name + ":", qualified_bounds(batches, pool), verdict(qualified_bounds(batches, pool), REQUIRED))
        for err in (0, 1, 2):
            for i in range(len(batches)):
                print(f"  ±{err}, batch {i+1}:", one_assay(batches, pool, REQUIRED, i, err))


if __name__ == "__main__":
    main()
