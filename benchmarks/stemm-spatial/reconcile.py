"""Exact rounded-column reconciliation of seabed bubble estimates in Flohr Table 2."""
import argparse
from fractions import Fraction as Q
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess

PDF_SHA='6c6bfbcf7edde275cad2e9d858bbe7063a6bc40ff7dac90812fd8d6feda27b98'
ROW=re.compile(r'^\s*(\d{3}(?:[–-]\d)?)\s+\d+/\s+D\+\d+\s+\d+\s+\d+\s+[\d.]+\s+\S+\s+([\d.]+)±[\d.]+\s+(\d+)\s+([\d.]+)\s+([\d.]+)±',re.M)


def band(text):
    digits=len(text.partition('.')[2])
    rat=Q(text)
    eps=Q(1,2*10**digits)
    return rat-eps,rat+eps


def intersect(a,b):
    return max(a[0],b[0]),min(a[1],b[1])


def distance(x,interval):
    lo,hi=interval
    return max(lo-x,x-hi,Q(0))


def analyze(n,q_text,e_text,total_text):
    if n<2 or band(q_text)[0]<=0:
        raise ValueError('expected a positive single-stream rate and multiple streams')
    e_band=band(e_text)
    q_low,q_high=band(q_text)
    flow_low,flow_high=band(total_text)
    ratio=(flow_low/q_high,flow_high/q_low)
    joint=intersect(e_band,ratio)
    grades=[Q(i,4) for i in range(n+3,4*n+1)]
    only=[k for k in grades if e_band[0]<=k<=e_band[1]]
    if joint[0]>joint[1]:
        return dict(status='published_columns_incompatible',printed_ratio_band=list(map(str,ratio)))
    exact=[k for k in grades if joint[0]<=k<=joint[1]]
    score=min(distance(k,joint) for k in grades)
    nearest=[k for k in grades if distance(k,joint)==score]
    # Intermittency-only model: per-stream mean is assigned grade times duty.
    # With all duty factors in [1-epsilon,1], every aggregate in this band
    # is attainable (apply one shared duty factor to any admissible grades).
    candidates=[k for k in grades if k>=joint[0]]
    chosen=min(candidates) if candidates else None
    epsilon=None if chosen is None else max(Q(0),(chosen-joint[1])/(chosen-1))
    # If only a denominator/count convention changes, keep the same quarter lattice.
    max_fit_count=next((m for m in range(n,0,-1)
        if any(joint[0]<=Q(i,4)<=joint[1] for i in range(m+3,4*m+1))),None)
    return dict(status='literal_fit' if exact else 'additional_convention_required',
                joint_equivalent_interval=list(map(str,joint)),printed_E_only_fits=list(map(str,only)),
                literal_joint_fits=list(map(str,exact)),closest_lattice_values=list(map(str,nearest)),
                smallest_absolute_aggregate_adjustment=str(score),
                necessary_abs_deviation_per_nonreference_weight=str(score/(n-1)),
                least_duty_loss_cap=str(epsilon) if epsilon is not None else None,
                all_on_equivalent_at_duty_threshold=str(chosen) if chosen is not None else None,
                smallest_drop_in_count_only=n-max_fit_count if max_fit_count is not None else None)


def parse(path):
    if sha256(Path(path).read_bytes()).hexdigest()!=PDF_SHA:
        raise ValueError('unexpected author manuscript PDF version')
    text=subprocess.check_output(['pdftotext','-f','6','-l','6','-layout',str(path),'-'],text=True)
    if 'Table 2' not in text or 'Total # of' not in text:
        raise ValueError('unexpected source table page')
    rows=ROW.findall(text)
    if len(rows)!=13 or len({r[0] for r in rows})!=13:
        raise ValueError('expected 13 identified table rows')
    return {dive.replace('–','-'): analyze(int(n),q,e,f) for dive,q,n,e,f in rows}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('pdf',type=Path)
    print(json.dumps(parse(p.parse_args().pdf),indent=2))
