"""Exact common extra sync error at which a fixed plan can fail."""
from fractions import Fraction as Q
from itertools import combinations

from affine import bias_bounds, compatible, feasible, in_window, selection


def vertex(rows):
    """Intersection of three supporting planes, or None."""
    mat=[list(map(Q,row)) for row in rows]
    for i in range(3):
        j=next((j for j in range(i,3) if mat[j][i]),None)
        if j is None:
            return None
        mat[i],mat[j]=mat[j],mat[i]
        scale=mat[i][i]
        mat[i]=[r/scale for r in mat[i]]
        for j in range(3):
            if j!=i and (scale:=mat[j][i]):
                mat[j]=[r-scale*t for r,t in zip(mat[j],mat[i])]
    return tuple(r[-1] for r in mat)


def closure_minimum(drift,lowers,uppers,markers):
    # a*d + b*c + g*extra <= rhs.
    rows=[(0,-1,0,-drift[0]),(0,1,0,drift[1]),(0,0,-1,0)]
    rows.extend((-1,q,0,-p) for p,q,_ in lowers)
    rows.extend((1,-q,0,p) for p,q in uppers)
    for t,s,e in markers:
        rows.extend([(1,t,-1,s-t+e),(-1,-t,-1,t-s+e)])
    best=None
    for active in combinations(rows,3):
        xyz=vertex(active)
        if xyz is None: continue
        d,c,z=xyz
        if ((best is None or (z,d,c)<best)
                and all(a*d+b*c+g*z<=r for a,b,g,r in rows)):
            best=(z,d,c)
    if best is None:
        raise ArithmeticError('expected a minimum in a nonempty bounded-clock problem')
    return best


def critical_extra(case,drift,selected,markers):
    """A threshold is unsafe at equality iff an actual bad clock is found there."""
    times=selection(case,selected)
    if not markers:
        raise ValueError('provide at least one sync marker for a precision budget')
    if not compatible(case,drift,markers):
        return dict(status='inconsistent_clock_calibration')
    candidates=[]
    for label,a,b,k in case.windows:
        if k==0: continue
        for i in range(len(times)+1):
            low,high=bias_bounds(case.offset)
            if i:
                low.append((times[i-1]-a,-a,True))
            if i<len(times):
                high.append((times[i]-a,-a))
            max_stop_idx=i+k-1
            if max_stop_idx<len(times):
                high.append((times[max_stop_idx]-b,-b))
            clock=feasible(*drift,low,high)
            if clock is None: continue
            z,d,c=closure_minimum(drift,low,high,markers)
            candidates.append((z,label,i,a,b,k,d,c,low,high))
    if not candidates:
        return dict(status='covered_even_without_markers')
    threshold=min(c[0] for c in candidates)
    witness=None
    for z,label,i,a,b,k,d,c,low,high in candidates:
        if z!=threshold: continue
        ml,mh=bias_bounds(case.offset,markers,threshold)
        actual=feasible(*drift,low+ml,high+mh)
        if actual is not None:
            u,v=in_window(times,a,b,*actual)
            if v-u>=k:
                raise ArithmeticError('clock did not produce its claimed miss')
            witness=dict(window=label,offset=str(actual[0]),drift=str(actual[1]),
                         count=v-u,required=k)
            break
    best=min(candidates,key=lambda row:row[:8])
    return dict(status='threshold',critical_extra=str(threshold),
                safe_at_equality=witness is None,witness=witness,
                limiting_clock=dict(window=best[1],offset=str(best[6]),drift=str(best[7])))
