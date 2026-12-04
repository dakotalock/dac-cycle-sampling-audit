"""Numerically enumerate phase extrema of piecewise-quadratic replay integrals."""
from reproduce import Curve, paths
from transfer import read_figure, replay
import argparse

def extrema(blank,sorbent,end,step):
    bi=blank.integral(0,end)
    base=bi-sorbent.integral(0,end)
    def values(p):
        s=sorbent.approximate(0,end,step,p)
        b=blank.approximate(0,end,step,p)
        return 100*((b-s)/base-1),100*((bi-s)/base-1)
    residues={0.0,float(step),end%step}
    for curve in (blank,sorbent):
        residues.update(t%step for t in curve.x if 0<t<end)
    edges=sorted(residues)
    obs=[list(),list()]
    for p in edges:
        for j,v in enumerate(values(p)):
            obs[j].append(v)
    for start,stop in zip(edges,edges[1:]):
        width=stop-start
        if width<1e-9:
            continue
        a,m,b=(values(start+width*t) for t in (.25,.5,.75))
        for j in (0,1):
            # Polynomial centered at the midpoint, with normalized coordinate v∈[-1,1].
            A=2*(a[j]+b[j]-2*m[j])
            B=b[j]-a[j]
            C=m[j]
            obs[j].extend((A-B+C,A+B+C))
            if A and abs(B)<2*abs(A):
                obs[j].append(C-B*B/(4*A))
    return tuple((min(v),max(v)) for v in obs)

def main():
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument("pdf")
    p=arg.parse_args()
    panels=read_figure(p.pdf)
    panels["5"]=list(map(Curve,paths(p.pdf)))
    print("panel,cap_s,cadence_s,both_min_pct,both_max_pct,both_worst_pct,keep_blank_min_pct,keep_blank_max_pct,keep_blank_worst_pct")
    for name,(b,s) in panels.items():
        for step in (60,30,10):
            end=750 if name=="5" else replay(b,s,step)[0]
            a,d=extrema(b,s,end,step)
            nums=(*a,max(map(abs,a)),*d,max(map(abs,d)))
            print(f"{name},{end},{step},"+",".join(f"{v:.6f}" for v in nums))

if __name__=="__main__":
    main()
