"""Exact optimistic heat-storage sizing; integer Wh, repeated finite horizon."""
from collections import deque
from itertools import product
from fractions import Fraction as Q
from pathlib import Path
import csv


def min_buffer(supply, demand):
    """Return (capacity, start, duration) or None for an energy-short period."""
    if not supply or len(supply)!=len(demand) or min(supply)<0 or min(demand)<0:
        raise ValueError('same-length nonempty nonnegative arrays required')
    n=len(supply)
    gap=[d-h for h,d in zip(supply,demand)]
    if sum(gap)>0:
        return None
    prefix=[0]
    for x in gap+gap:
        prefix.append(prefix[-1]+x)
    candidates=deque()
    best=(0,0,0)
    for e in range(1,2*n):
        s=e-1
        if s<n:
            while candidates and prefix[candidates[-1]]>=prefix[s]:
                candidates.pop()
            candidates.append(s)
        while candidates and candidates[0]<e-n:
            candidates.popleft()
        if candidates:
            s=candidates[0]
            total=prefix[e]-prefix[s]
            if total>best[0]:
                best=(total,s,e-s)
    return best


def construct(supply,demand):
    """Return a periodic feasible inventory trajectory at the minimum."""
    b=min_buffer(supply,demand)
    if b is None:
        return None
    net=[d-h for h,d in zip(supply,demand)]
    n=len(net)
    need=[0]*(2*n+1)
    for i in range(2*n-1,-1,-1):
        need[i]=max(0,net[i%n]+need[i+1])
    inventory=need[:n+1]
    assert inventory[0]==inventory[n] and max(inventory)==b[0]
    return inventory


def lossy_buffer(supply,demand,alpha):
    """Exact cyclic capacity with hourly inventory retention alpha, or None."""
    alpha=Q(alpha)
    if not 0<alpha<=1:
        raise ValueError('retention must be in (0,1]')
    b=min_buffer(supply,demand)
    if b is None:
        return None
    if alpha==1:
        return Q(b[0])
    n=len(supply)
    z=Q(1)/alpha
    mul=[z**j for j in range(1,n+1)]
    gap=[d-h for h,d in zip(supply,demand)]*2
    contents=[]
    for t in range(n):
        full=top=Q(0)
        for j in range(n):
            full+=mul[j]*gap[t+j]
            if j<n-1:
                top=max(top,full)
        if full+(mul[-1]-1)*top>0:
            return None
        contents.append(top)
    for t in range(n):
        assert alpha*contents[t]+supply[t]-demand[t]>=contents[(t+1)%n]
    return max(contents)


def requirements(starts, heat):
    if any(not 0<=h<=22 for h in starts) or len(heat)!=2:
        raise ValueError('need two-hour cycles that stay within each day')
    out=[0]*(24*len(starts))
    for j,h in enumerate(starts):
        out[24*j+h:24*j+h+2]=heat
    return out


def causal(supply,allowed,first_heat):
    """Start on available current-hour heat, or at the last allowed start."""
    if not allowed or sorted(set(allowed))!=list(allowed) or len(supply)%24:
        raise ValueError('ordered distinct starts and whole days required')
    return tuple(next((a for a in allowed if supply[j+a]>=first_heat),allowed[-1])
                 for j in range(0,len(supply),24))


def oracle(supply, allowed, heat):
    """Enumerate all same-output schedules, choosing lexicographically on ties."""
    days=len(supply)//24
    best=None
    # Each possible daily two-hour draw has an unavoidable local deficit cut.
    # Max of the per-day minima lower-bounds every global schedule.
    local=max(min(max(0,heat[0]-supply[j+h],heat[1]-supply[j+h+1],
                      sum(heat)-supply[j+h]-supply[j+h+1]) for h in allowed)
              for j in range(0,len(supply),24))
    # Often a constant schedule attains the cut, avoiding exhaustive work.
    for h in allowed:
        starts=(h,)*days
        r=min_buffer(supply,requirements(starts,heat))
        if r is not None and r[0]==local:
            return r[0],starts,r[1],r[2],'daily deficit cut'
    for starts in product(allowed,repeat=days):
        r=min_buffer(supply,requirements(starts,heat))
        if r is not None and (best is None or r[0]<best[0]):
            best=(r[0],starts,r[1],r[2])
    return (*best,'enumeration') if best is not None else None


def load():
    file=Path(__file__).with_name('denver-solar.csv')
    with file.open(newline='') as f:
        rows=list(csv.DictReader(f))
    expected=[f'201804{i:02d}{h:02d}' for i in range(1,15) for h in range(24)]
    if [r['hour_lst'] for r in rows]!=expected:
        raise ValueError('wrong timestamps or missing data')
    return expected,[Q(r['irradiance_wh_m2']) for r in rows]


def run():
    time,solar=load()
    windows=list(range(10,15))
    for off in (0,168):
        print(f'Week starting {time[off][:8]} local solar time')
        readout=lambda i: time[off+i%168]
        for area in (Q('2.5'),Q(3),Q(4)):
            supply=[int(x*area) for x in solar[off:off+168]]
            heat=(2500,2500)
            print(f'effective area {area} m^2; supply {sum(supply)/1000:.3f} kWh; equal heat draw 35 kWh')
            or_cap,o,k,h,method=oracle(supply,windows,heat)
            for label, starts in [('fixed hour 17',(17,)*7),('fixed hour 12',(12,)*7),
                                  ('causal',causal(supply,windows,heat[0])),
                                  ('oracle',o)]:
                draw=requirements(starts,heat)
                cap,k,length=min_buffer(supply,draw)
                detail=f'; certificate={method}' if label=='oracle' else ''
                assert label!='oracle' or cap==or_cap
                # One loss sensitivity at the central collector equivalent area.
                if area==3:
                    loss=lossy_buffer(supply,draw,Q('.995'))
                    detail+=f'; 0.5%/h loss B={float(loss/1000):.3f} kWh' if loss is not None else '; 0.5%/h infeasible'
                print(f'{label:14}: B={cap/1000:.3f} kWh; starts={starts}; gap {readout(k)} + {length} h{detail}')
        print()


if __name__=='__main__':
    run()
