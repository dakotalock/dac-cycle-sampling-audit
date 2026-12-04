"""Exact smallest anchored common blank amplitude for monotone sampled mass traces."""
from fractions import Fraction as Q
from pathlib import Path
from hashlib import sha256
import json
import sys


def longest(y, eps, anchored):
    """Longest path to each time; one prefix maximum per run."""
    prefix = [(-r[0],0) for r in y]
    dist = [Q(0)]
    pred = [None]
    for v in range(1,len(y[0])):
        cost,k = max((prefix[k][0]+r[v]-2*eps[k], k) for k,r in enumerate(y))
        u = prefix[k][1]
        if not anchored and cost<=0:
            dist.append(Q(0))
            pred.append(None)
        else:
            dist.append(cost)
            pred.append((u,k))
        for k,r in enumerate(y):
            val=dist[v]-r[v]
            if val>prefix[k][0]:
                prefix[k]=(val,v)
    return dist,pred


def reconstruct(v, pred):
    edges=[]
    while pred[v] is not None:
        u,k=pred[v]
        edges.append((u,v,k))
        v=u
    return edges[::-1]


def fit(obs, radii):
    y=[list(map(Q,r)) for r in obs]
    eps=list(map(Q,radii))
    if (not y or not y[0] or any(len(r)!=len(y[0]) for r in y)
            or len(eps)!=len(y) or any(q<0 for q in eps)):
        raise ValueError('expected aligned nonempty traces and one nonnegative radius per trace')
    f,pf=longest(y,eps,False)
    a,pa=longest(y,eps,True)
    j=max(range(len(f)),key=f.__getitem__)
    h=max(range(len(a)),key=a.__getitem__)
    if a[h]>=f[j]/2:
        radius,kind,path=a[h],'from_anchor',reconstruct(h,pa)
    else:
        radius,kind,path=f[j]/2,'between_readings',reconstruct(j,pf)
    blank=[max(u,v-radius) for u,v in zip(a,f)]
    # Smallest monotone trajectory that stays above all corrected lower bands.
    latent=[]
    for row,e in zip(y,eps):
        x=[r-b-e for r,b in zip(row,blank)]
        for v in range(len(x)-2,-1,-1):
            x[v]=max(x[v],x[v+1])
        latent.append(x)
    return dict(minimum=radius,kind=kind,path=path,blank=blank,latent=latent)


def verify(obs, radii, fit_result):
    """Check a supplied feasibility witness and a tight lower-bound path."""
    y=[list(map(Q,r)) for r in obs]
    eps=list(map(Q,radii))
    B=fit_result['minimum']
    b=fit_result['blank']
    x=fit_result['latent']
    n=len(y[0])
    assert B>=0 and b[0]==0 and len(b)==n and max(map(abs,b))<=B
    assert len(x)==len(y)
    for row,e,trace in zip(y,eps,x):
        assert len(trace)==n
        assert all(a>=c for a,c in zip(trace,trace[1:]))
        assert all(abs(r-v-w)<=e for r,v,w in zip(row,trace,b))
    path=fit_result['path']
    assert fit_result['kind'] in ('from_anchor','between_readings')
    if B==0 and not path:
        return
    assert path and all(0<=u<v<n and 0<=k<len(y) for u,v,k in path)
    assert all(edge[1]==nxt[0] for edge,nxt in zip(path,path[1:]))
    one=fit_result['kind']=='from_anchor'
    assert not one or path[0][0]==0
    value=sum(y[k][v]-y[k][u]-2*eps[k] for u,v,k in path)
    assert value==B*(1 if one else 2)


def replay(path):
    import fitz
    from replay import PANELS,COLORS,SHA,read_panel,interp
    if sha256(path.read_bytes()).hexdigest()!=SHA: raise ValueError('unexpected PDF digest')
    doc=fitz.open(path)
    results={}
    for p,(_,_,_,_,_,end) in PANELS.items():
        names=list(COLORS)
        traces=[read_panel(doc,p,k)[1] for k in names]
        table={}
        for start in (5,10,15):
            times=list(range(start,end+1))
            mass=[[Q(format(interp(series,t),'.3f')) for t in times] for series in traces]
            cases={}
            for e in ('0','0.05','0.10','0.20','0.35'):
                eps=Q(e)
                outputs={}
                for label,inputs in [(names[0],[0]),(names[1],[1]),('common',[0,1])]:
                    obs=[mass[i] for i in inputs]; radii=[eps]*len(inputs)
                    f=fit(obs,radii)
                    verify(obs,radii,f)
                    outputs[label]={'required_pp':float(f['minimum']),
                        'bound':f['kind'],
                        'path':[[times[u],times[v],names[inputs[k]]] for u,v,k in f['path']]}
                cases[e]=outputs
            table[str(start)]=cases
        results[p]=table
    return results


if __name__=='__main__':
    print(json.dumps(replay(Path(sys.argv[1])),separators=(",",":")))
