"""Exact schedule audit and least-cost design with one affine clock map."""
from bisect import bisect_left
from fractions import Fraction as Q
import argparse
import json

from planner import Case, rat, problem, flow_and_potential, verify_arcs


def feasible(lo, hi, lowers, uppers):
    """Eliminate clock bias via lower <= upper, retaining open boundaries.

    Each lower is (constant, coefficient, strict); each upper is closed.
    Return (bias, drift) in the feasible set or None.
    """
    lo_open=hi_open=False
    for intercept,slope,strict in lowers:
        for cap,rate in uppers:
            p,q=slope-rate,cap-intercept
            if p==0:
                if q<0 or q==0 and strict:
                    return None
                continue
            cut=q/p
            if p>0:
                if cut<hi:
                    hi,hi_open=cut,strict
                elif cut==hi:
                    hi_open|=strict
            else:
                if cut>lo:
                    lo,lo_open=cut,strict
                elif cut==lo:
                    lo_open|=strict
    if lo>hi or lo==hi and (lo_open or hi_open):
        return None
    c=(lo+hi)/2
    lower=max(p+q*c for p,q,s in lowers)
    upper=min(p+q*c for p,q in uppers)
    return (lower+upper)/2,c


def in_window(times,a,b,delta,c):
    scale=1+c
    return bisect_left(times,scale*a+delta),bisect_left(times,scale*b+delta)


def bias_bounds(offset,markers=(),extra=Q(0)):
    lowers=[(offset[0],Q(0),False)]
    uppers=[(offset[1],Q(0))]
    for t,stamp,err in markers:
        lowers.append((stamp-t-err-extra,-t,False))
        uppers.append((stamp-t+err+extra,-t))
    return lowers,uppers


def compatible(case,drift,markers):
    return feasible(*drift,*bias_bounds(case.offset,markers)) is not None


def selection(case,selected):
    offered={t for t,_ in case.offers}
    if len(set(selected))!=len(selected) or not set(selected)<=offered:
        raise ValueError('selected times must be distinct offered readings')
    return tuple(sorted(case.existing+tuple(selected)))


def frontier(times,a,b,offset,drift,markers=()):
    """Shortest attainable covered block for each feasible first rank."""
    n=len(times)
    base_low,base_high=bias_bounds(offset,markers)
    for i in range(n+1):
        lowers=base_low.copy()
        uppers=base_high.copy()
        if i:
            lowers.append((times[i-1]-a,-a,True))
        if i<n:
            uppers.append((times[i]-a,-a))
        clock=feasible(*drift,lowers,uppers)
        if clock is None:
            continue
        lo,hi=i,n
        while lo<hi:
            j=(lo+hi)//2
            trial=feasible(*drift,lowers,uppers+[(times[j]-b,-b)])
            if trial is None:
                lo=j+1
            else:
                hi,clock=j,trial
        if in_window(times,a,b,*clock)!=(i,lo):
            raise ArithmeticError('returned clock does not realize its interval')
        yield i,lo,clock


def coverage(case,drift,times,markers=()):
    rows=[]
    for label,a,b,k in case.windows:
        i,j,(d,c)=min(frontier(times,a,b,case.offset,drift,markers),key=lambda x:x[1]-x[0])
        rows.append(dict(window=label,minimum_count=j-i,required=k,
                         worst_offset=str(d),worst_drift=str(c),
                         observed_times=list(map(str,times[i:j]))))
    return rows


def audit(case,drift,selected,markers=()):
    ts=selection(case,selected)
    if not compatible(case,drift,markers):
        return dict(status='inconsistent_clock_calibration')
    rows=coverage(case,drift,ts,markers)
    return dict(status='covered' if all(r['minimum_count']>=r['required'] for r in rows)
                else 'coverage_failed',windows=rows)


def groups_for_plan(case,drift,markers=()):
    offers=tuple(t for t,_ in case.offers)
    ts=tuple(sorted(case.existing+offers))
    groups={}
    for label,a,b,k in case.windows:
        for i,j,(d,c) in frontier(ts,a,b,case.offset,drift,markers):
            oi,oj=in_window(offers,a,b,d,c)
            existing=(j-i)-(oj-oi)
            need=k-existing
            if need>oj-oi:
                return None,dict(window=label,worst_offset=str(d),worst_drift=str(c),
                                 already=existing,available=oj-oi,required=k)
            if need>groups.get((oi,oj),0):
                groups[oi,oj]=need
    return groups,None


def solve(case,drift,markers=()):
    if not compatible(case,drift,markers):
        return dict(status="inconsistent_clock_calibration")
    groups,bad=groups_for_plan(case,drift,markers)
    if bad is not None:
        return dict(status='impossible_with_available_times',witness=bad)
    n,bal,arcs=problem(case,groups)
    flow,p=flow_and_potential(n,bal,arcs)
    bits=[b-a for a,b in zip(p,p[1:])]
    cost=verify_arcs(case,groups,bits,flow)
    selected=[t for (t,_),take in zip(case.offers,bits) if take]
    outcome=audit(case,drift,selected,markers)
    if outcome['status']!='covered':
        raise ArithmeticError('computed plan failed fixed-schedule audit')
    return dict(status='optimal',cost=cost,selected_times=list(map(str,selected)),
                selected_binary=bits,dual_arc_flows=flow,audit=outcome)


def verify(case,drift,result,markers=()):
    if not compatible(case,drift,markers):
        raise ValueError("clock calibration is inconsistent")
    groups,bad=groups_for_plan(case,drift,markers)
    if bad is not None or result['status']!='optimal':
        raise ValueError('expected a feasible optimal-schedule report')
    bits=result['selected_binary']
    value=verify_arcs(case,groups,bits,result['dual_arc_flows'])
    times=[t for (t,_),take in zip(case.offers,bits) if take]
    report=audit(case,drift,times,markers)
    if (value!=result['cost'] or list(map(str,times))!=result['selected_times']
            or report['status']!='covered' or report!=result['audit']):
        raise ValueError('report does not match its clock audit and certificate')
    return value


def parse_drift(v):
    lo,hi=map(rat,v)
    if not -1<lo<=hi:
        raise ValueError('require an ordered drift band strictly above -1')
    return lo,hi


def parse_markers(records):
    markers=tuple(tuple(rat(r[k]) for k in ('controller','logger','error')) for r in records)
    if any(e<0 for _,_,e in markers):
        raise ValueError('marker error radii must be nonnegative')
    return markers


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('scenario')
    p.add_argument('--drift',required=True,metavar='LOW,HIGH')
    p.add_argument('--markers',metavar='JSON',help='paired sync timestamps and hard errors')
    mode=p.add_mutually_exclusive_group(required=True)
    mode.add_argument('--audit',metavar='PLAN',help='read selected_times from a planner JSON report')
    mode.add_argument('--solve',action='store_true')
    mode.add_argument('--verify',metavar='REPORT')
    mode.add_argument('--critical-extra',metavar='PLAN',help='extra marker error that first permits a miss')
    args=p.parse_args()
    with open(args.scenario) as f:
        case=Case.parse(json.load(f,parse_float=str))
    drift=parse_drift(args.drift.split(','))
    markers=()
    if args.markers:
        with open(args.markers) as f:
            markers=parse_markers(json.load(f,parse_float=str))
    if args.critical_extra:
        from sync_precision import critical_extra
        with open(args.critical_extra) as f:
            selected=list(map(rat,json.load(f,parse_float=str)['selected_times']))
        report=critical_extra(case,drift,selected,markers)
    elif args.audit:
        with open(args.audit) as f:
            selected=list(map(rat,json.load(f,parse_float=str)['selected_times']))
        report=audit(case,drift,selected,markers)
    elif args.verify:
        with open(args.verify) as f:
            report={'verified_optimal_cost':verify(case,drift,json.load(f),markers)}
    else:
        report=solve(case,drift,markers)
    print(json.dumps(report,indent=2))


if __name__=='__main__':
    main()
