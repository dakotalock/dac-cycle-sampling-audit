"""Source trace replay and finite-horizon payback stress test (Python 3.10+)."""
import csv
from fractions import Fraction as F
from itertools import accumulate
from pathlib import Path

HERE=Path(__file__).parent
MW=F("44.0095")  # mg CO2 / mmol
PLOT=F(".01")  # illustrative radius per arm per point, not a confidence bound


def load():
    with (HERE/"curves.csv").open() as s:
        records=list(csv.DictReader(s))
    traces={}
    for arm in ("dry","humid"):
        pairs=[(int(r["cycle"]),F(r["uptake_mmol_g"])) for r in records if r["regime"]==arm]
        if [i for i,_ in pairs] != list(range(1,31)):
            raise ValueError("expected 30 plotted cycles for each arm")
        traces[arm]=[v for _,v in pairs]
    return traces


def cumulative_advantage(humid,dry,plot=PLOT,humid_correction=0):
    """Humid minus dry interval; optional upward-only humid bias allowance."""
    if len(humid)!=len(dry) or min(plot,humid_correction)<0:
        raise ValueError("lengths must match and allowances be nonnegative")
    for n,x in enumerate(accumulate(h-d for h,d in zip(humid,dry)),1):
        yield x,x-2*n*plot,x+2*n*plot+n*humid_correction


def net_interval(trace,n,retention,operating,replacement,plot=PLOT):
    """kg/kg unit conversion deliberately omitted; all burdens mmol CO2e/g."""
    if not (1<=n<=len(trace) and 0<=retention<=1 and min(operating,replacement,plot)>=0):
        raise ValueError("invalid horizon or ledger")
    lo=sum(max(F(0),q-plot) for q in trace[:n])
    hi=sum(q+plot for q in trace[:n])
    return retention*lo-n*operating-replacement,retention*hi-n*operating-replacement


def cost_as_mg(q_mmol_g,reference_mass_mg=25):
    return q_mmol_g*reference_mass_mg/1000*MW


def fmt(x):
    return f"{float(x):.6f}"


def write():
    d=load()
    a=list(cumulative_advantage(d["humid"],d["dry"]))
    with (HERE/"prefixes.csv").open("w",newline="") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(["cycle","dry_uptake_sum_mmol_g","humid_uptake_sum_mmol_g",
                    "humid_minus_dry_mmol_g","contrast_low_plot_only","contrast_high_plot_only"])
        for i,(x,y,(gap,lo,hi)) in enumerate(zip(accumulate(d["dry"]),accumulate(d["humid"]),a),1):
            w.writerow([i,*map(fmt,(x,y,gap,lo,hi))])
    with (HERE/"payback-sensitivity.csv").open("w",newline="") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(["regime","cycle","retained_fraction","op_mmol_co2e_g_per_cycle",
                    "max_supported_replacement_burden_lower","max_supported_replacement_burden_upper"])
        for k,x in d.items():
            for n in (10,20,30):
                for eta in (F(".6"),F(".8"),F(1)):
                    for op in (F(".35"),F(".45"),F(".55")):
                        b=net_interval(x,n,eta,op,0)
                        w.writerow([k,n,*map(fmt,(eta,op,*b))])
    print("first nominal dry-lead horizon",next(i for i,(x,_,_) in enumerate(a,1) if x<0))
    print("last robust humid-lead, first robust dry-lead under plot stress",
          max(i for i,(_,lo,_) in enumerate(a,1) if lo>0),
          min(i for i,(_,_,hi) in enumerate(a,1) if hi<0))
    x,lo,hi=a[-1]
    print("30-cycle humid minus dry",*map(fmt,(x,lo,hi)))
    print("humid-only mean upward correction to tie, nominal; after best-case plot shift",
          *map(fmt,(-x/30,-hi/30)))
    print("that mass correction for 25 mg",*map(fmt,(cost_as_mg(-x/30),cost_as_mg(-hi/30))))
    for k,x in d.items():
        print(k,"30-cycle sum",fmt(sum(x)),"replacement cap at 0.45 operational, 100% retained:",
              *map(fmt,net_interval(x,30,1,F(".45"),0)))


if __name__=="__main__":
    write()
