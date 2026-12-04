"""Minimum-cost sample design over a continuous band of clock offsets."""
from bisect import bisect_left
from dataclasses import dataclass
from fractions import Fraction as F
import argparse
import json

def rat(v):
    if isinstance(v,bool):
        raise ValueError("Expected a rational time")
    return F(str(v))

def natural(v):
    if type(v) is not int or v<0:
        raise ValueError("Counts and costs must be nonnegative JSON integers")
    return v

@dataclass(frozen=True)
class Case:
    offset: tuple
    existing: tuple
    offers: tuple
    windows: tuple

    @classmethod
    def parse(cls, data):
        lo,hi=map(rat,data["offset"])
        ex=tuple(sorted(map(rat,data.get("existing",[]))))
        cs=tuple(sorted((rat(v["time"]),natural(v["cost"])) for v in data["candidates"]))
        ws=tuple((w["label"],rat(w["start"]),rat(w["stop"]),natural(w["need"]))
                 for w in data["windows"])
        times=ex+tuple(t for t,c in cs)
        if lo>hi or len(set(times))!=len(times) or not ws or any(a>=b for _,a,b,_ in ws):
            raise ValueError("Use one ordered offset band, unique times, and nonempty windows")
        if any(not isinstance(x[0],str) for x in ws) or len({x[0] for x in ws})!=len(ws):
            raise ValueError("Window labels must be unique strings")
        return cls((lo,hi),ex,cs,ws)

def test_offsets(band,a,b,times):
    lo,hi=band
    return sorted({lo,hi}|{q for t in times for q in (t-a,t-b) if lo<q<hi})

def index_range(sorted_times,a,b,d):
    return bisect_left(sorted_times,a+d),bisect_left(sorted_times,b+d)

def group(case):
    """Return compressed deficit intervals or a hard infeasibility witness."""
    t=tuple(x for x,_ in case.offers)
    groups={}
    for label,a,b,k in case.windows:
        for d in test_offsets(case.offset,a,b,t+case.existing):
            i,j=index_range(t,a,b,d)
            u,v=index_range(case.existing,a,b,d)
            need=k-(v-u)
            if need>j-i:
                return None,dict(window=label,offset=str(d),already=v-u,
                                 available=j-i,required=k)
            if need>groups.get((i,j),0):
                groups[i,j]=need
    return groups,None

def problem(case,groups):
    prices=[0,*[cost for _,cost in case.offers],0]
    n=len(case.offers)
    balance=[prices[i]-prices[i+1] for i in range(n+1)]
    arcs=[]
    for i in range(n):
        arcs.extend([(i,i+1,1),(i+1,i,0)])
    arcs.extend((j,i,-k) for (i,j),k in sorted(groups.items()))
    return n,balance,arcs

@dataclass
class Edge:
    u: int
    v: int
    cost: int
    cap: int

def shortest(size,edges,source=None):
    # All-zero initialization is a zero-length super-source to every vertex.
    dist=[0]*size if source is None else [None]*size
    if source is not None:
        dist[source]=0
    pred=[None]*size
    for _ in range(size):
        changed=False
        for j,e in enumerate(edges):
            if not e.cap or dist[e.u] is None:
                continue
            x=dist[e.u]+e.cost
            if dist[e.v] is None or x<dist[e.v]:
                dist[e.v]=x
                pred[e.v]=j
                changed=True
        if not changed:
            return dist,pred
    raise ArithmeticError("Unexpected negative residual cycle")

def flow_and_potential(n,balance,arcs):
    source,sink=n+1,n+2
    total=sum(b for b in balance if b>0)
    es=[]
    def put(u,v,c,q):
        es.extend([Edge(u,v,c,q),Edge(v,u,-c,0)])
    for u,v,c in arcs:
        put(u,v,c,total+1)
    for i,b in enumerate(balance):
        if b>0:
            put(source,i,0,b)
        if b<0:
            put(i,sink,0,-b)
    remaining=total
    while remaining:
        d,p=shortest(n+3,es,source)
        if d[sink] is None:
            raise ArithmeticError("Could not route the dual supply")
        path=[]
        v=sink
        while v!=source:
            j=p[v]
            if j is None or len(path)>=n+3:
                raise ArithmeticError("Broken residual predecessor path")
            path.append(j)
            v=es[j].u
        q=min([es[j].cap for j in path]+[remaining])
        for j in path:
            es[j].cap-=q
            es[j^1].cap+=q
        remaining-=q
    original_residual=es[:2*len(arcs)]
    p,_=shortest(n+1,original_residual)
    return [es[2*i+1].cap for i in range(len(arcs))],p

def verify_certificate(case,chosen,flow):
    groups,bad=group(case)
    if bad is not None:
        raise ValueError("Cannot verify a schedule for an infeasible input")
    return verify_arcs(case,groups,chosen,flow)

def verify_arcs(case,groups,chosen,flow):
    """Validate optimality for a supplied set of interval constraints."""
    n,need,arcs=problem(case,groups)
    if (len(chosen)!=n or any(type(i) is not int or i not in (0,1) for i in chosen)
        or len(flow)!=len(arcs) or any(type(x) is not int or x<0 for x in flow)):
        raise ValueError("Invalid binary plan or nonnegative integer arc flows")
    ps=[0]
    for v in chosen:
        ps.append(ps[-1]+v)
    b=[0]*(n+1)
    value=0
    for (u,v,w),f in zip(arcs,flow):
        if ps[v]-ps[u]>w:
            raise ValueError("Plan does not meet all clock-window requirements")
        b[u]+=f
        b[v]-=f
        value-=w*f
    price=sum(x*c for x,(_,c) in zip(chosen,case.offers))
    if b!=need or price!=value:
        raise ValueError("Certificate does not establish that the plan is cheapest")
    return price

def coverage(case,times):
    out=[]
    ts=tuple(sorted(times))
    for name,a,b,k in case.windows:
        def count(d):
            i,j=index_range(ts,a,b,d)
            return j-i
        d=min(test_offsets(case.offset,a,b,ts),key=count)
        out.append(dict(window=name,worst_offset=str(d),minimum_count=count(d),required=k))
    return out

def solve(case):
    groups,bad=group(case)
    before=coverage(case,case.existing)
    if bad is not None:
        return dict(status="impossible_with_available_times",witness=bad,existing=before)
    n,bal,arcs=problem(case,groups)
    f,p=flow_and_potential(n,bal,arcs)
    chosen=[j-i for i,j in zip(p,p[1:])]
    price=verify_certificate(case,chosen,f)
    ts=tuple(t for (t,_),x in zip(case.offers,chosen) if x)
    return dict(status="optimal",cost=price,selected_times=list(map(str,ts)),existing=before,
                after=coverage(case,case.existing+ts),selected_binary=chosen,dual_arc_flows=f)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("scenario")
    p.add_argument("--verify",metavar="REPORT")
    a=p.parse_args()
    with open(a.scenario) as f:
        case=Case.parse(json.load(f,parse_float=str))
    if a.verify:
        with open(a.verify) as f:
            r=json.load(f)
        if r["status"]!="optimal":
            raise ValueError("Only optimal-schedule certificates are checked by --verify")
        bits=r["selected_binary"]
        cost=verify_certificate(case,bits,r["dual_arc_flows"])
        times=tuple(t for (t,_),x in zip(case.offers,bits) if x)
        if (cost!=r["cost"] or list(map(str,times))!=r["selected_times"]
            or r["existing"]!=coverage(case,case.existing)
            or r["after"]!=coverage(case,case.existing+times)):
            raise ValueError("Certificate and report do not agree")
        print(json.dumps({"verified_optimal_cost":cost}))
    else:
        print(json.dumps(solve(case),indent=2))

if __name__=="__main__":
    main()
