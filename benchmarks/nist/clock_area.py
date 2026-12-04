"""Compare dense integration sensitivity to timestamp shifts and coarse logging."""
from bisect import bisect_left,bisect_right
from fractions import Fraction as Q
import json
import sys

from reproduce import Curve,paths
from transfer import read_figure
from continuous import extrema as cadence_extrema


class ExactCurve:
    """Piecewise-linear digitized trace with exact cumulative area."""
    def __init__(self,xy):
        self.x,self.y=map(tuple,zip(*xy))
        if len(self.x)<2 or any(x>y for x,y in zip(self.x,self.x[1:])) or self.x[0]==self.x[-1]:
            raise ValueError('trace timestamps must be ordered and span positive time')
        pre=[Q(0)]
        for a,b,y,z in zip(self.x,self.x[1:],self.y,self.y[1:]):
            pre.append(pre[-1]+(b-a)*(y+z)/2)
        self.pre=pre

    def index(self,t):
        if not self.x[0]<=t<=self.x[-1]:
            raise ValueError('outside plotted coverage')
        return bisect_right(self.x,t)-1

    def value(self,t):
        i=self.index(t)
        if i==len(self.x)-1: return self.y[i]
        return self.y[i]+(self.y[i+1]-self.y[i])*(t-self.x[i])/(self.x[i+1]-self.x[i])

    def cumul(self,t):
        i=self.index(t)
        return self.pre[i]+(t-self.x[i])*(self.y[i]+self.value(t))/2

    def integral(self,a,b):
        return self.cumul(b)-self.cumul(a)

    def variation(self,a,b):
        vals=[self.value(a)]+[y for x,y in zip(self.x,self.y) if a<x<=b]+[self.value(b)]
        return sum(abs(y-x) for x,y in zip(vals,vals[1:]))


def extrema(sequence,a,b,delta):
    """Exact extrema for one common shift across signed weighted traces."""
    def score(u):
        return sum(sign*c.integral(a+u,b+u) for sign,c in sequence)
    def grad(u):
        return sum(sign*(c.value(b+u)-c.value(a+u)) for sign,c in sequence)
    knots={-delta,delta}
    knots.update(x-t for _,c in sequence for x in c.x for t in (a,b) if -delta<x-t<delta)
    ks=sorted(knots)
    candidates=ks.copy()
    for l,r in zip(ks,ks[1:]):
        p,q=(3*l+r)/4,(l+3*r)/4
        s,t=grad(p),grad(q)
        if s!=t:
            root=p-s*(q-p)/(t-s)
            if l<root<r:
                candidates.append(root)
    values=[(score(u),u) for u in candidates]
    return min(values),max(values)


def line_envelope(lines,l,r):
    # Integrate min/max over a cell where the competing functions are affine.
    roots={l,r}
    for i,(m,b) in enumerate(lines):
        for n,d in lines[i+1:]:
            if m!=n:
                u=(d-b)/(m-n)
                if l<u<r: roots.add(u)
    xs=sorted(roots)
    total=[Q(0),Q(0)]
    for a,b in zip(xs,xs[1:]):
        at_m=[m*(a+b)/2+y for m,y in lines]
        total[0]+=(b-a)*min(at_m)
        total[1]+=(b-a)*max(at_m)
    return total


def warp_envelope(c,a,b,d):
    """Sharp integral inf/sup for arbitrary measurable pointwise shifts."""
    edges={a,b}
    edges.update(t+sign*d for t in c.x for sign in (-1,1) if a<t+sign*d<b)
    xs=sorted(edges)
    terms=[Q(0),Q(0)]
    for l,r in zip(xs,xs[1:]):
        p,q=(3*l+r)/4,(l+3*r)/4
        lines=[]
        for shift in (-d,d):
            y,z=c.value(p+shift),c.value(q+shift)
            m=(z-y)/(q-p)
            lines.append((m,y-m*p))
        mid=(l+r)/2
        ys=c.y[bisect_right(c.x,mid-d):bisect_left(c.x,mid+d)]
        if ys:
            lines.extend([(Q(0),min(ys)),(Q(0),max(ys))])
        totals=line_envelope(lines,l,r)
        for j,v in enumerate(totals): terms[j]+=v
    return terms


def rounded_curve(c):
    # Record a deterministic rational version of the PDF-derived vertices.
    # Retain vertical runs as jumps at the same displayed timestamp.
    return ExactCurve([(Q(f'{x:.8f}'),Q(f'{y:.8f}')) for x,y in c.points])


def compare(bl,so,a,b,d):
    a0=bl.integral(a,b)-so.integral(a,b)
    if a0<=0: raise ValueError('nonpositive dense paired area')
    sh=extrema([(1,bl),(-1,so)],a,b,d)
    bb=extrema([(1,bl)],a,b,d)
    ss=extrema([(1,so)],a,b,d)
    ind_lo=bb[0][0]-ss[1][0]
    ind_hi=bb[1][0]-ss[0][0]
    warp_bl=warp_envelope(bl,a,b,d)
    warp_so=warp_envelope(so,a,b,d)
    warp=max(a0-(warp_bl[0]-warp_so[1]),warp_bl[1]-warp_so[0]-a0)
    varied=min(2*d,b-a)*(bl.variation(a-d,b+d)+so.variation(a-d,b+d))
    return dict(dense_equivalent_s=round(float(a0),7),
                shared_worst_pct=round(float(100*max(abs(a0-p[0]) for p in sh)/a0),7),
                independent_worst_pct=round(float(100*max(a0-ind_lo,ind_hi-a0)/a0),7),
                arbitrary_independent_warp_worst_pct=round(float(100*warp/a0),7),
                variation_bound_pct=round(float(100*varied/a0),7))


def run(pdf):
    cases=read_figure(pdf)
    cases['5']=list(map(Curve,paths(pdf)))
    out={}
    for name,(b,s) in cases.items():
        curves=[rounded_curve(c) for c in (b,s)]
        end={'3a':140,'3b':280,'3c':430,'5':750}[name]
        out[name]={}
        for close in (end,10):
            a,z=Q(1),Q(close)
            key=f'1_to_{close}'
            out[name][key]={}
            for d in ('0.0058','0.0201','0.25','1'):
                out[name][key][d]=compare(*curves,a,z,Q(d))
            if close==end:
                by,sample=(Curve([(x-1,y) for x,y in c.points]) for c in (b,s))
                out[name][key]['dense_blank_sparse_sorbent_worst_pct']={
                    str(h):round(max(map(abs,cadence_extrema(by,sample,close-1,h)[1])),7)
                    for h in (10,60)}
    return out


if __name__=='__main__':
    print(json.dumps(run(sys.argv[1]),indent=2))
