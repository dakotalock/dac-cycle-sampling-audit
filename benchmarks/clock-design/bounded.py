"""Audit and repair capture sampling under changing but bounded relative clock rate."""
from bisect import bisect_left
from fractions import Fraction as Q
import argparse
import json

from planner import Case,rat,problem,flow_and_potential,verify_arcs
from affine import parse_markers,selection


def bounds(case,markers):
    return [(Q(0),*case.offset)]+[(t,s-t-e,s-t+e) for t,s,e in markers]


def conflict(bands,k):
    for ti,lo,_ in bands:
        for tj,_,hi in bands:
            if lo>hi+k*abs(ti-tj):
                return dict(controller_a=str(ti),controller_b=str(tj),lower_a=str(lo),
                            upper_b=str(hi),max_offset_change=str(k*abs(ti-tj)))
    return None


def read_bounds(bands,k,t):
    return (max(lo-k*abs(t-s) for s,lo,hi in bands),
            min(hi+k*abs(t-s) for s,lo,hi in bands))


def combine_lower(a,b):
    # When lower endpoints tie, strict dominates in a lexicographic maximum.
    return max(a,b)


def midpoint(low,strict,high):
    if low>high or low==high and strict:
        return None
    return (low+high)/2


def endpoint_pair(a,b,span):
    la,ao,ua=a
    lb,bo,ub=b
    if midpoint(la,ao,ua) is None or midpoint(lb,bo,ub) is None:
        return None
    lo,strict=combine_lower((la,ao),(lb-span,bo))
    x=midpoint(lo,strict,min(ua,ub+span))
    if x is None:
        return None
    lo,strict=combine_lower((lb,bo),(x-span,False))
    y=midpoint(lo,strict,min(ub,x+span))
    return None if y is None else (x,y)


def interval(ts,a,b,ea,eb):
    return bisect_left(ts,a+ea),bisect_left(ts,b+eb)


def frontier(times,a,b,k,bands):
    """Least inclusive attainable timestamp block per first rank."""
    alo,ahi=read_bounds(bands,k,a)
    blo,bhi=read_bounds(bands,k,b)
    span=k*(b-a)
    n=len(times)
    for i in range(n+1):
        lower=(alo,False) if i==0 else combine_lower((alo,False),(times[i-1]-a,True))
        upper=ahi if i==n else min(ahi,times[i]-a)
        left=(*lower,upper)
        pair=endpoint_pair(left,(blo,False,bhi),span)
        if pair is None:
            continue
        lo,hi=i,n
        while lo<hi:
            j=(lo+hi)//2
            trial=endpoint_pair(left,(blo,False,min(bhi,times[j]-b)),span)
            if trial is None:
                lo=j+1
            else:
                hi,pair=j,trial
        if interval(times,a,b,*pair)!=(i,lo):
            raise ArithmeticError('inconsistent endpoint witness')
        yield i,lo,pair


def full_clock(bands,k,a,b,ea,eb):
    """Witness values to interpolate linearly; extend constantly outside."""
    exact=[*bands,(a,ea,ea),(b,eb,eb)]
    ts=sorted({t for t,_,_ in exact})
    return [[str(t),str(min(u+k*abs(t-s) for s,_,u in exact))] for t in ts]


def audit(case,k,selected,markers):
    ts=selection(case,selected)
    bands=bounds(case,markers)
    bad=conflict(bands,k)
    if bad is not None:
        return dict(status='inconsistent_clock_calibration',witness=bad)
    out=[]
    for label,a,b,need in case.windows:
        i,j,(ea,eb)=min(frontier(ts,a,b,k,bands),key=lambda x:x[1]-x[0])
        out.append(dict(window=label,minimum_count=j-i,required=need,
                        mapped_window=[str(a+ea),str(b+eb)],
                        observed_times=list(map(str,ts[i:j])),
                        clock_offset_knots=full_clock(bands,k,a,b,ea,eb)))
    return dict(status='covered' if all(r['minimum_count']>=r['required'] for r in out)
                else 'coverage_failed',windows=out)


def groups(case,k,markers):
    bands=bounds(case,markers)
    bad=conflict(bands,k)
    if bad is not None:
        return None,dict(status='inconsistent_clock_calibration',witness=bad)
    offers=tuple(t for t,_ in case.offers)
    ts=tuple(sorted(case.existing+offers))
    out={}
    for label,a,b,need in case.windows:
        for i,j,(ea,eb) in frontier(ts,a,b,k,bands):
            oi,oj=interval(offers,a,b,ea,eb)
            have=j-i-(oj-oi)
            if j-i<need:
                return None,dict(status='impossible_with_available_times',witness=dict(
                    window=label,required=need,already=have,available=oj-oi,
                    mapped_window=[str(a+ea),str(b+eb)],
                    clock_offset_knots=full_clock(bands,k,a,b,ea,eb)))
            if need-have>out.get((oi,oj),0):
                out[oi,oj]=need-have
    return out,None


def solve(case,k,markers):
    intervals,bad=groups(case,k,markers)
    if bad is not None: return bad
    n,bal,arcs=problem(case,intervals)
    flows,p=flow_and_potential(n,bal,arcs)
    bits=[y-x for x,y in zip(p,p[1:])]
    cost=verify_arcs(case,intervals,bits,flows)
    ts=[t for (t,_),on in zip(case.offers,bits) if on]
    r=audit(case,k,ts,markers)
    if r['status']!='covered': raise ArithmeticError('fixed schedule failed coverage audit')
    return dict(status='optimal',cost=cost,selected_times=list(map(str,ts)),
                selected_binary=bits,dual_arc_flows=flows,audit=r)


def verify(case,k,markers,report):
    intervals,bad=groups(case,k,markers)
    if bad is not None or report['status']!='optimal':
        raise ValueError('expected an optimal scheduling report for a consistent case')
    bits=report['selected_binary']
    v=verify_arcs(case,intervals,bits,report['dual_arc_flows'])
    ts=[t for (t,_),on in zip(case.offers,bits) if on]
    r=audit(case,k,ts,markers)
    if r['status']!='covered' or (v,list(map(str,ts)),r)!=(report['cost'],report['selected_times'],report['audit']):
        raise ValueError('report does not match its integer certificate and coverage')
    return v


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('scenario')
    p.add_argument('--max-rate',required=True)
    p.add_argument('--markers',metavar='JSON')
    mode=p.add_mutually_exclusive_group(required=True)
    mode.add_argument('--audit',metavar='PLAN')
    mode.add_argument('--solve',action='store_true')
    mode.add_argument('--verify',metavar='REPORT')
    args=p.parse_args()
    k=rat(args.max_rate)
    if not 0<=k<1:
        p.error('max-rate must lie in [0,1)')
    with open(args.scenario) as f: case=Case.parse(json.load(f,parse_float=str))
    markers=()
    if args.markers:
        with open(args.markers) as f: markers=parse_markers(json.load(f,parse_float=str))
    if args.audit:
        with open(args.audit) as f: ts=list(map(rat,json.load(f,parse_float=str)['selected_times']))
        r=audit(case,k,ts,markers)
    elif args.verify:
        with open(args.verify) as f: r=dict(verified_optimal_cost=verify(case,k,markers,json.load(f)))
    else:
        r=solve(case,k,markers)
    print(json.dumps(r,indent=2))


if __name__=='__main__':
    main()
