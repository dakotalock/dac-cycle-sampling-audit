"""Exact bounded-drift checks on the DIFFERENTIAL CO2 correction (mmol/g)."""
import csv
from fractions import Fraction as F
import sys
from pathlib import Path
from payback import HERE, cumulative_advantage, load

GAP = list(cumulative_advantage(load()["humid"],load()["dry"]))[-1]


def optimal_checks(n,k):
    """Medoids of balanced contiguous blocks, for equal cycle weights."""
    if not 1<=k<=n:
        raise ValueError("need 1 <= checks <= cycles")
    m,r=divmod(n,k)
    start=1
    checks=[]
    for size in [m]*(k-r)+[m+1]*r:
        checks.append(start+(size-1)//2)
        start+=size
    return tuple(checks)


def reach(n,s):
    if not s:
        raise ValueError("empty check set")
    return sum(min(abs(i-j) for j in s) for i in range(1,n+1))


def correction_envelope(n, checks, drift):
    """checks maps cycle to (lower, upper); drift is per-cycle hard rate cap."""
    if n<1 or drift<0 or not checks or not all(1<=i<=n and lo<=hi
                                                 for i,(lo,hi) in checks.items()):
        raise ValueError("invalid horizon or check bounds")
    rows=list(checks.items())
    if any(lo > hi + drift*abs(i-j)
           for i,(lo,_) in rows for j,(_,hi) in rows):
        raise ValueError("no correction path fits the declared drift and readings")
    return [(max(lo-drift*abs(i-j) for j,(lo,_) in rows),
             min(hi+drift*abs(i-j) for j,(_,hi) in rows))
            for i in range(1,n+1)]


def contrast(n, checks, drift, raw_interval):
    b=correction_envelope(n,checks,drift)
    return tuple(raw_interval[j]+sum(row[j] for row in b) for j in (0,1))


def minimum_zero_checks(n,target,radius,drift):
    """Min k whose optimally placed near-zero readings certify a strict dry lead."""
    return next((k for k in range(1,n+1)
                 if n*radius+drift*reach(n,optimal_checks(n,k)) < target),None)


def write():
    n=30; nominal,lo,hi=GAP
    target=-hi
    p=HERE/"water-check-design.csv"
    with p.open("w",newline="") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(["hypothetical_drift_mmol_g_per_cycle","anchor_radius_mmol_g",
                    "minimum_anchors_if_all_centered_at_zero","anchor_cycles",
                    "worst_case_upper_contrast_mmol_g"])
        for d in map(F,(".005",".01",".02",".03",".04",".06",".10")):
            for rad in map(F,("0",".02",".04",".08")):
                k=minimum_zero_checks(n,target,rad,d)
                if k is None:
                    w.writerow([float(d),float(rad),"","",""])
                    continue
                a=optimal_checks(n,k)
                w.writerow([float(d),float(rad),k," ".join(map(str,a)),
                            f"{float(hi+n*rad+d*reach(n,a)):.6f}"])
    for k in (1,2,3,4,30):
        a=optimal_checks(n,k)
        interval=contrast(n,{i:(F("-.02"),F(".02")) for i in a},F(".02"),(lo,hi))
        print(k,a,"distance",reach(n,a),"contrast",*[f"{float(x):.6f}" for x in interval])


if __name__=="__main__":
    if len(sys.argv)==2:
        import json
        job=json.loads(Path(sys.argv[1]).read_text())
        b={int(k):tuple(map(F,v)) for k,v in job["checks"].items()}
        interval=contrast(30,b,F(job["drift"]),GAP[1:])
        print("corrected humid-minus-dry interval:",*[str(x) for x in interval])
    else:
        write()
