"""Audit alignment and scoreability of Petzall et al. long-run CO2 records."""
from bisect import bisect_left, bisect_right
import argparse
import csv
from datetime import datetime, timedelta
from hashlib import sha256
from io import TextIOWrapper
import json
import math
from statistics import mean, median
from zipfile import ZipFile

ARCHIVE_SHA = "3777aca04e7dcdaa6c89cb38ebe0de854c9432ed7061d028501db265443d2688"
PREFIX = "Open Access Data - CEJ/Long Cycling Experiment/"
CONTROL = PREFIX+"2023-11-29 406 two week cycle_02_CstV_3h_rest_time_02_CstV_C01.txt"
CO2 = PREFIX+"Aranet4_1181C_2024-02-08T12_00_300000.csv"
OFFSETS = [-120,-60,0,60,120]
EPOCH=datetime(1970,1,1)

def seconds(raw,fmt):
    return (datetime.strptime(raw,fmt)-EPOCH).total_seconds()

def rows(z,name,delim,fmt,col,header):
    with z.open(name) as f:
        r=csv.reader(TextIOWrapper(f,encoding="utf-8-sig"),delimiter=delim)
        keys=next(r)
        if keys[col]!=header:
            raise ValueError("Unexpected channel in "+name)
        prev=None
        for line in r:
            if not line:
                continue
            t=seconds(line[0],fmt)
            if prev is not None and t<=prev:
                raise ValueError("Ordering violation in "+name)
            prev=t
            if line[col].strip():
                val=float(line[col])
                if math.isfinite(val):
                    yield t,val

def pulses(control):
    prev=None
    start=None
    maxgap=0.0
    out=[]
    for t,v in control:
        if v>=3 and start is None:
            start=t
            maxgap=0 if prev is None else t-prev
            left_closed=prev is not None
        elif start is not None:
            maxgap=max(maxgap,t-prev)
            if v<3:
                out.append((start,t,left_closed and maxgap<=15))
                start=None
        prev=t
    if start is not None:
        out.append((start,prev,False))
    return out

def ppm_change(ts,ys,start,stop):
    # pre-on [-120,0); around off [-60,+60). Both are half-open.
    a,b,c,d=[bisect_left(ts,t) for t in (start-120,start,stop-60,stop+60)]
    if b-a<2 or d-c<2:
        return None
    if any(y-x>90 for x,y in zip(ts[a:d-1],ts[a+1:d])):
        return None
    return mean(ys[c:d])-mean(ys[a:b])

def fmt(t):
    return (EPOCH+timedelta(seconds=t)).isoformat(sep=" ")

def med(values):
    return median(values) if values else None

def audit(z):
    ctl=list(rows(z,CONTROL,"\t","%m/%d/%Y %H:%M:%S.%f",3,"control/V"))
    co2=list(rows(z,CO2,",","%d/%m/%Y %H:%M:%S",1,"Carbon dioxide(ppm)"))
    ts,ys=zip(*co2)
    all_e=pulses(ctl)
    complete=[(s,e) for s,e,ok in all_e if ok]
    if len(complete)<200:
        raise ValueError("Fixed early/late event windows would overlap")
    # A likely clock/date mistake must not be reported as ordinary missing observations.
    if not (ts[0]<=complete[0][0]<complete[-1][1]<=ts[-1]):
        raise ValueError("The recorded calendar coverages do not enclose the complete events")
    values=[[ppm_change(ts,ys,s+k,e+k) for k in OFFSETS] for s,e in complete]
    keeps=[all(x is not None for x in rec) for rec in values]
    out=[]
    for j,k in enumerate(OFFSETS):
        x=[r[j] for r in values if r[j] is not None]
        pre=[r[j] for r,ok in zip(values[:100],keeps[:100]) if ok]
        post=[r[j] for r,ok in zip(values[-100:],keeps[-100:]) if ok]
        core=[r[j] for r,ok in zip(values,keeps) if ok]
        out.append(dict(offset_s=k,scoreable=len(x),core_median_ppm=med(core),
                        early_core_count=len(pre),late_core_count=len(post),
                        early_median_ppm=med(pre),late_median_ppm=med(post),
                        late_early_ratio=median(post)/median(pre) if pre and post and median(pre)!=0 else None))
    t_first,t_last=ctl[0][0],ctl[-1][0]
    i,j=bisect_left(ts,t_first),bisect_right(ts,t_last)
    preceding=ts[i-1] if i else None
    following=ts[j] if j<len(ts) else None
    extra=[]
    for name in sorted(z.namelist()):
        if not name.lower().endswith(".csv") or name==CO2:
            continue
        with z.open(name) as f:
            header=next(csv.reader(TextIOWrapper(f,encoding="utf-8-sig",errors="replace")),[])
        if header[:2]!=["Time(dd/mm/yyyy)","Carbon dioxide(ppm)"]:
            continue
        series=list(rows(z,name,",","%d/%m/%Y %H:%M:%S",1,"Carbon dioxide(ppm)"))
        if series:
            extra.append(dict(member=name,first=fmt(series[0][0]),last=fmt(series[-1][0]),
                              co2_rows_in_electrical_log=sum(t_first<=t<=t_last for t,v in series)))
    bounds=[x for x in complete if 285<=x[1]-x[0]<=315]
    span=[t for t in ts if complete[0][0]<=t<=complete[-1][1]]
    gaps=[(a,b) for a,b in zip(span,span[1:]) if b-a>90]
    scored_no_shift=[(s,e) for (s,e),r in zip(complete,values) if r[2] is None]
    return dict(electrical_rows=len(ctl),electrical_first=fmt(ctl[0][0]),
                electrical_last=fmt(ctl[-1][0]),co2_valid_rows=len(co2),
                co2_rows_in_electrical_log=j-i,
                co2_rows_within_event_span=len(span),
                sensor_last_before_electrical=fmt(preceding) if preceding is not None else None,
                sensor_first_after_electrical=fmt(following) if following is not None else None,
                bracketing_separation_days=(following-preceding)/86400 if None not in (preceding,following) else None,
                detected_events=len(all_e),
                incomplete_electrical=len(all_e)-len(complete),complete_electrical=len(complete),
                complete_near_five_minutes=len(bounds),first_complete_on=fmt(complete[0][0]),
                last_complete_off=fmt(complete[-1][1]),sensor_gaps_over_90_s=len(gaps) if len(span)>=2 else None,
                other_aranet_exports=extra,
                longest_gaps=[dict(start=fmt(a),end=fmt(b),seconds=b-a) for a,b in
                              sorted(gaps,key=lambda t:t[1]-t[0],reverse=True)[:5]],
                all_offsets_scoreable=sum(keeps),unscoreable_no_shift=len(scored_no_shift),
                offsets=out)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive")
    args=p.parse_args()
    with open(args.archive,"rb") as f:
        if hashlib_digest(f)!=ARCHIVE_SHA:
            raise SystemExit("Source archive hash mismatch.")
    with ZipFile(args.archive) as z:
        print(json.dumps(audit(z),indent=2))

def hashlib_digest(f):
    h=sha256()
    while block:=f.read(1024*1024):
        h.update(block)
    return h.hexdigest()

if __name__=="__main__":
    main()
