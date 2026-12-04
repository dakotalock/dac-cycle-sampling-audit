"""Reconstruct the displayed NIST Fig. 5 vector curves, not raw instrument data."""
from bisect import bisect_right
from hashlib import sha256
from pathlib import Path
import argparse
import math

PDF_SHA = "53d669eea34d890c048ba48341fa513547d544dc8f52681a7794bc9c06a8b594"
Q_L_MIN = 0.500
Y_CO2 = 400e-6
MOLAR_VOLUME_STP_L = 8.31446261815324 * 273.15 / 100  # 100 kPa IUPAC STP
MASS_KG = 0.000249  # figures 3/4 say 249 mg; Figure 5 itself does not repeat it
AS_MOL_KG = Q_L_MIN * Y_CO2 / (MOLAR_VOLUME_STP_L * 60 * MASS_KG)

def paths(filename):
    import fitz
    if sha256(Path(filename).read_bytes()).hexdigest() != PDF_SHA:
        raise ValueError("Source PDF does not match the hash for this digitization.")
    with fitz.open(filename) as doc:
        ds = doc[20].get_drawings()  # page 21, Fig. 5, lower panel (not Fig. 4)
    x0, x700 = ds[123]["rect"].x0, ds[149]["rect"].x0
    y0, y1 = ds[156]["rect"].y0, ds[176]["rect"].y0
    def norm(p):
        return ((p.x-x0)*700/(x700-x0),(y0-p.y)/(y0-y1))
    out = []
    for index, dashed in ((197,True),(198,False)):
        d = ds[index]
        m = d["items"]
        if len(m) < 2000 or any(i[0]!="l" for i in m) or bool(d["dashes"]!="[] 0")!=dashed:
            raise ValueError("Expected dashed bypass and solid sorbent vector paths")
        if any(a[2]!=b[1] for a,b in zip(m,m[1:])):
            raise ValueError("Noncontiguous path")
        points = [norm(m[0][1])] + [norm(i[2]) for i in m]
        if any(x>xp for (x,y),(xp,yp) in zip(points,points[1:])):
            raise ValueError("Nonmonotone plot time")
        out.append(points)
    return out

class Curve:
    def __init__(self,xy):
        self.points=xy
        self.x=[x for x,y in xy]
    def __call__(self,x):
        if not self.x[0]<=x<=self.x[-1]:
            raise ValueError("No extrapolation of the displayed curve")
        j=bisect_right(self.x,x)
        if j==len(self.x):
            return self.points[-1][1]
        (a,y),(b,z)=self.points[j-1:j+1]
        return y+(x-a)*(z-y)/(b-a)
    def integral(self,a,b):
        xy=[(a,self(a))]+[(x,y) for x,y in self.points if a<x<b]+[(b,self(b))]
        return trapz(xy)
    def approximate(self,a,b,h,phase):
        ts=[a]
        t=a+(phase or h)
        while t<b:
            ts.append(t)
            t+=h
        ts.append(b)
        return trapz([(v,self(v)) for v in ts])

def trapz(xy):
    return math.fsum((b-a)*(y+z)/2 for (a,y),(b,z) in zip(xy,xy[1:]))

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf")
    a=parser.parse_args()
    blank,sample=map(Curve,paths(a.pdf))
    print(f"common plotted coverage: {max(blank.x[0],sample.x[0]):.3f}–"
          f"{min(blank.x[-1],sample.x[-1]):.3f} s")
    close=750
    ib=blank.integral(0,close)
    area=ib-sample.integral(0,close)
    print(f"0–{close} s equivalent full-concentration lag: {area:.6f} s")
    print(f"nominal uptake: {area*AS_MOL_KG:.9f} mol/kg (249 mg assumed)")
    for end in (600,650,700,750,775):
        print(f"window closing at {end} s: "
              f"{(blank.integral(0,end)-sample.integral(0,end))*AS_MOL_KG:.9f}")
    print("cadence, dense bypass + sparse sorbent; both sparse (range over integer phases)")
    for step in (10,30,60,120):
        rows=[]
        for phase in range(step):
            s=sample.approximate(0,close,step,phase)
            b=blank.approximate(0,close,step,phase)
            rows.append(((ib-s)*AS_MOL_KG,(b-s)*AS_MOL_KG))
        both=tuple((min(a),max(a)) for a in zip(*rows))
        print(step, *(f"{lo:.9f}–{hi:.9f}" for lo,hi in both))
    for start,stop in [(650,750),(700,750)]:
        plateau=blank.integral(start,stop)/(stop-start)
        print(f"normalize at mean bypass, {start}–{stop} s ({plateau:.8f}): "
              f"{area*AS_MOL_KG/plateau:.9f}")
    print(f"1 s of fully developed signal: {AS_MOL_KG:.9f} mol/kg")

if __name__=="__main__":
    main()
