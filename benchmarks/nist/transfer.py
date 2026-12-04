"""Figure 3 replay: compare fixed logging rules with the published vector paths."""
from hashlib import sha256
from pathlib import Path
from reproduce import Curve, PDF_SHA, MOLAR_VOLUME_STP_L
import argparse

PANEL = {
    "3a": (2,3,11,31,52,53),
    "3b": (75,76,84,104,125,126),
    "3c": (148,150,184,204,225,226),
}
MASS_KG=0.000249
CONVERSION=(.500*.01)/(60*MOLAR_VOLUME_STP_L*MASS_KG)

def read_figure(filename):
    import fitz
    if sha256(Path(filename).read_bytes()).hexdigest()!=PDF_SHA:
        raise ValueError("Unexpected public NIST PDF version")
    with fitz.open(filename) as pdf:
        page=pdf[19]
        if "Figure 3:" not in page.get_text():
            raise ValueError("Unexpected plot page")
        drawings=page.get_drawings()
    out={}
    for name,(i0,i50,i20,i1,ib,ic) in PANEL.items():
        t0,t50=(drawings[i]["rect"].x0 for i in (i0,i50))
        y0,y1=(drawings[i]["rect"].y0 for i in (i20,i1))
        curves=[]
        for k,blank in [(ib,True),(ic,False)]:
            d=drawings[k]
            items=d["items"]
            if (len(items)<300 or any(v[0]!="l" for v in items)
                or (d["dashes"]!="[] 0")!=blank
                or any(a[2]!=b[1] for a,b in zip(items,items[1:]))):
                raise ValueError("Unrecognized trace path")
            points=[items[0][1]]+[v[2] for v in items]
            if any(a.x>b.x for a,b in zip(points,points[1:])):
                raise ValueError("Reversed plot time")
            curves.append(Curve([((p.x-t0)*50/(t50-t0),(y0-p.y)/(y0-y1)) for p in points]))
        out[name]=curves
    return out

def replay(blank,sorbent,step):
    end=int(min(blank.x[-1],sorbent.x[-1])//10)*10
    bi,si=blank.integral(0,end),sorbent.integral(0,end)
    base=bi-si
    if base<=0:
        raise ValueError("Expected positive baseline area")
    both,dense=[],[]
    for p in range(step):
        sample=sorbent.approximate(0,end,step,p)
        sparse_blank=blank.approximate(0,end,step,p)
        both.append(100*((sparse_blank-sample)/base-1))
        dense.append(100*((bi-sample)/base-1))
    return end,base,both,dense

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("pdf")
    a=p.parse_args()
    print("panel,cap_s,nominal_mol_kg,cadence_s,both_min_pct,both_max_pct,both_worst_pct,keep_blank_min_pct,keep_blank_max_pct,keep_blank_worst_pct")
    for panel,(b,s) in read_figure(a.pdf).items():
        for step in (60,30,10,5,2,1):
            end,ref,sl,dl=replay(b,s,step)
            stats=lambda l:(min(l),max(l),max(map(abs,l)))
            print(f"{panel},{end},{ref*CONVERSION:.8f},{step},"+",".join(f"{v:.6f}" for v in (*stats(sl),*stats(dl))))

if __name__=="__main__":
    main()
