"""Zeolite archive audit: monotone time-trace bounds, not process predictions."""
import csv
from fractions import Fraction as F
from hashlib import sha256
from itertools import accumulate
from pathlib import Path
import sys

HERE=Path(__file__).parent
SAMPLES=("Z-5A","HZ-5A-APTMS","HZ-5A-TMPED")
IN_PPM=F(400)
RATE=F(".05")*F(".0004")*101325/(F("8.314462618")*F("298.15"))
# RATE is mmol inlet CO2/min: ideal-gas liters and mol-to-mmol factors cancel.


def read(root):
    rows=[]
    bt=root/"breakthrough"
    beds={r["sample"]:r for r in csv.DictReader((bt/"beds.csv").open())}
    for s in SAMPLES:
        pt=sorted((F(r["time_min"]),F(r["C_C0"])) for r in
                  csv.DictReader((bt/f"{s}.csv").open()))
        sat=next(i for i,(_,x) in enumerate(pt) if x>=1)
        cap=sorted((F(r["pressure_bar"]),F(r["uptake_mmol_g"])) for r in
                   csv.DictReader((root/"isotherms"/f"{s}_CO2_25C.csv").open()))
        used=[bt/"beds.csv",bt/f"{s}.csv",root/"isotherms"/f"{s}_CO2_25C.csv"]
        rows.append((s,F(beds[s]["mass_g"]),pt[:sat+1],cap,used))
    return rows


def interp(nodes,x):
    for (a,b),(c,d) in zip(nodes,nodes[1:]):
        if a<=x<=c and c>a:
            return b+(d-b)*(x-a)/(c-a)
    return None


def trapezoids(nodes):
    return sum((b-a)*(2-y-z)/2 for (a,y),(b,z) in zip(nodes,nodes[1:]))


def min_monotone_radius(y):
    return max(a-b for i,a in enumerate(y) for b in y[i:])/2


def area(nodes,r):
    """Sharp area range on [0,last]; before first sample is not forced to zero."""
    if r<0 or not nodes or nodes[0][0]<0:
        raise ValueError("invalid trace or radius")
    if not all(a[0]<b[0] for a,b in zip(nodes,nodes[1:])):
        raise ValueError("need increasing times")
    if any(not 0<=y<=1 for _,y in nodes):
        raise ValueError("monotone passive trace requires recorded values in [0,1]")
    lo=list(accumulate((max(F(0),y-r) for _,y in nodes),max))
    upper=[min(F(1),y+r) for _,y in nodes]
    hi=list(reversed(list(accumulate(reversed(upper),min))))
    if any(a>b for a,b in zip(lo,hi)):
        return None
    a=nodes[0][0]*(1-hi[0]); b=nodes[0][0]
    for i in range(1,len(nodes)):
        dt=nodes[i][0]-nodes[i-1][0]
        a+=dt*(1-hi[i])
        b+=dt*(1-lo[i-1])
    return a,b,lo[-1]


def flow_window(q,Qlo,Qhi):
    """Common multiplicative net inlet scale that could align fixed-window uptake."""
    if min(q,Qhi)<=0 or Qlo<0 or Qlo>Qhi:
        raise ValueError("invalid flows/uptakes")
    return q/Qhi, None if Qlo==0 else q/Qlo


def fmt(x):
    return "" if x is None else f"{float(x):.6f}"


def write(root):
    files=set()
    results=[]
    for s,m,nodes,cap,paths in read(root):
        files.update(paths)
        q_iso=interp(cap,F(".0004"))
        q_1bar=interp(cap,F(1))
        last=nodes[-1][0]
        nominal=RATE/m*trapezoids([(F(0),F(0)),*nodes])
        rmin=min_monotone_radius([y for _,y in nodes])*IN_PPM
        A,B,terminal_lo=area(nodes,F(".025"))
        q_low,q_high=RATE/m*A,RATE/m*B
        lo_scale,hi_scale=flow_window(q_iso,q_low,q_high) if q_iso else (None,None)
        tail_hours=None
        if q_iso is not None and q_iso>q_high and terminal_lo<1:
            tail_hours=(q_iso-q_high)/(RATE/m*(1-terminal_lo))/60
        results.append([s,len(nodes),last,nominal,q_iso,q_1bar,RATE/m*last,rmin,
                        q_low,q_high,lo_scale,hi_scale,tail_hours])
    with (HERE/"results.csv").open("w",newline="") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(["sample","n_nodes","first_nominal_saturation_min",
                    "pwl_mmol_g","pure_400ppm_mmol_g","pure_1bar_mmol_g",
                    "all_inlet_mmol_g","min_ppm_for_monotone_compatibility",
                    "lo_mmol_g_at_10ppm","hi_mmol_g_at_10ppm",
                    "min_common_flow_scale","max_common_flow_scale",
                    "min_tail_hours_if_nondecreasing_at_nominal_flow"])
        for s,n,*values in results:
            w.writerow([s,n,*map(fmt,values)])
    with (HERE/"inputs.sha256").open("w") as f:
        for x in sorted(files):
            f.write(f"{sha256(x.read_bytes()).hexdigest()}  {x.relative_to(root)}\n")


if __name__=="__main__":
    write(Path(sys.argv[1]))
