"""Exact affine consistency and bounded-rate checks on Syntalos clock estimates."""
from bisect import bisect_right
from collections import defaultdict
from fractions import Fraction as Q
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import json
import sys

START=7332363441
SIZE=7333078026
HASH='5062012eb091b9c080f75c001def086d7a79671fe0ff96c0913ed86bd7433481'
HOUR=3_600_000_000


def upper_hull(lines):
    """Upper envelope of lines with strictly increasing slopes."""
    hull=[]
    begins=[]
    for m,b in lines:
        while hull:
            pm,pb=hull[-1]
            x=Q(pb-b,m-pm)
            if not begins or x>begins[-1]:
                break
            hull.pop()
            begins.pop()
        if hull:
            begins.append(x)
        hull.append((m,b))
    return hull,begins


def affine_fit(pts):
    """Smallest common symmetric error radius for any affine fit."""
    if len(pts)<2:
        raise ValueError('need at least two distinct timestamps')
    if any(a[0]>=b[0] for a,b in zip(pts,pts[1:])):
        raise ValueError('timestamps must be strictly increasing')
    u,ux=upper_hull((-t,y) for t,y in reversed(pts))
    v,vx=upper_hull((t,-y) for t,y in pts)
    best=None
    for c in set(ux+vx):
        m,b=u[bisect_right(ux,c)]
        n,d=v[bisect_right(vx,c)]
        top=m*c+b
        neg_bottom=n*c+d
        r=(top+neg_bottom)/2
        candidate=(r,c,(top-neg_bottom)/2)
        if best is None or candidate<best:
            best=candidate
    return best


def rate_conflict(pts,rate,e):
    """First exact contradiction with |offset change| <= rate*dt."""
    prior=[None,None]
    for t,y in pts:
        for j,sy in enumerate((y,-y)):
            z=sy-rate*t
            if prior[j] is not None and z-prior[j][0]>2*e:
                return (prior[j][1],t)
            if prior[j] is None or z<prior[j][0]:
                prior[j]=(z,t)
    return None


def anchor_errors(pts,indices):
    errors=[]
    for i,j in zip(indices,indices[1:]):
        t0,y0=pts[i]
        t1,y1=pts[j]
        slope=Q(y1-y0,t1-t0)
        errors.extend((abs(y-y0-slope*(t-t0)),t) for t,y in pts[i+1:j])
    return max(errors) if errors else (Q(0),None)


def summarized(pts):
    start,end=pts[0][0],pts[-1][0]
    mid=min(range(1,len(pts)-1),key=lambda i:abs(pts[i][0]*2-start-end))
    r,c,d=affine_fit(pts)
    e2,t2=anchor_errors(pts,[0,len(pts)-1])
    e3,t3=anchor_errors(pts,[0,mid,len(pts)-1])
    sections=defaultdict(list)
    for t,y in pts:
        sections[t//(HOUR//2)].append((t,y))
    blocks=[b for b in sections.values() if b[-1][0]-b[0][0]>=25*60*1_000_000]
    radii=sorted(affine_fit(b)[0] for b in blocks)
    return dict(records=len(pts),span_hours=round((end-start)/HOUR,6),
                minimax_affine_radius_us=round(float(r),3),
                minimax_rate_ppm=round(float(c)*1e6,3),
                worst_heldout_resid_two_anchors_us=round(float(e2),3),
                worst_heldout_resid_three_anchors_us=round(float(e3),3),
                worst_two_anchor_master_time_us=t2,worst_three_anchor_master_time_us=t3,
                nonoverlap_half_hour_blocks=len(radii),
                largest_half_hour_minimax_radius_us=round(float(max(radii)),3),
                median_half_hour_minimax_radius_us=round(float((radii[len(radii)//2]+radii[(len(radii)-1)//2])/2),3),
                max_adjacent_secant_ppm_no_observation_slack=round(float(max(
                   abs(Q(b[1]-a[1],b[0]-a[0])) for a,b in zip(pts,pts[1:]))*1e6),3),
                rate_conflict_with_1ms_obs_error={str(ppm):rate_conflict(pts,Q(ppm,1_000_000),1000)
                                                  for ppm in (10,25,50,100)})


def main(tail):
    from edlio.dataio.tsyncfile import LegacyTSyncFile
    data=tail.read_bytes()
    if len(data)!=SIZE-START or sha256(data).hexdigest()!=HASH:
        raise ValueError('unexpected range data hash or size')
    results={}
    with TemporaryDirectory() as temp:
        sparse=Path(temp)/'sparse.zip'
        with sparse.open('wb') as f:
            f.seek(START)
            f.write(data)
        with ZipFile(sparse) as z:
            files=sorted(n for n in z.namelist() if '/syntalos_internal/' in n and n.endswith('/offsets.tsync'))
            for src in files:
                target=Path(z.extract(src,temp))
                clock=LegacyTSyncFile(target)
                if clock.time_labels!=('approx-master-time','sync-offset') or tuple(map(str,clock.time_units))!=('microsecond',)*2:
                    raise ValueError('unexpected log schema')
                label=target.parent.name
                original=[tuple(map(int,p)) for p in clock.times]
                if not original:
                    results[label]=dict(status='empty_source_log',records=0)
                    continue
                pts=[(t,y) for t,y in original if t>=HOUR]
                results[label]=dict(source_sha256=sha256(target.read_bytes()).hexdigest(),
                                    original_rows=len(original),post_first_hour=summarized(pts))
    return results


if __name__=='__main__':
    print(json.dumps(main(Path(sys.argv[1])),indent=2))
