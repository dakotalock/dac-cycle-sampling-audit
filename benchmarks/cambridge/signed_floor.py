"""A tracer-free signed endpoint screen, conditional on a bounded gas source."""
import csv
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
import sys
from zipfile import ZipFile
from reproduce import ARCHIVE, LABELS, MEMBER, parse

HERE=Path(__file__).parent


def lower_deficit(start, end, outside_floor, e_start=0, e_end=0, retention=(0,1)):
    """Exact lower bound on the effective signed sink, not proven sorbent uptake.

    Inputs are compatible dry concentrations on one calibrated scale.
    outside_floor bounds ALL source streams for the complete window.
    """
    r0,r1=retention
    if min(e_start,e_end,outside_floor)<0 or not 0<=r0<=r1<=1:
        raise ValueError("invalid error, exterior floor or retention")
    low=max(F(0),start-e_start)
    high=end+e_end
    if high<0:
        raise ValueError("end reading cannot be nonnegative")
    return min(r*low+(1-r)*outside_floor for r in (r0,r1))-high


def positive_floor_threshold(start,end,e_start,e_end):
    """Minimum outside floor to strictly certify with r unknown in [0,1]."""
    high=end+e_end
    if max(F(0),start-e_start)<=high:
        return None
    return high  # must strictly exceed


def first_breach(trace,floor,e,horizon):
    return next((t for t in range(1,horizon+1)
                 if t in trace and lower_deficit(trace[0],trace[t],floor,e,e)>0),None)


def archive_traces(path):
    h=sha256()
    with path.open("rb") as f:
        for block in iter(lambda:f.read(1024*1024),b""):
            h.update(block)
    if h.hexdigest()!=ARCHIVE:
        raise ValueError("archive hash mismatch")
    with ZipFile(path) as z:
        return parse(z.read(MEMBER))


def write(traces):
    horizon=min(30,*(max(t) for t in traces))
    with (HERE/"signed-floor-results.csv").open("w",newline="") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(["run","window_min","start_ppm","end_ppm","assumed_all_source_floor_ppm",
                    "assumed_individual_endpoint_radius_ppm","effective_sink_lower_bound_ppm",
                    "first_strict_breach_min","outside_floor_required_strictly_above_ppm"])
        for lbl,t in zip(LABELS,traces):
            for b in (0,50,100,300,350,400):
                for e in (0,10,25,50):
                    lo=lower_deficit(t[0],t[horizon],b,e,e)
                    w.writerow([lbl,horizon,t[0],t[horizon],b,e,lo,first_breach(t,b,e,horizon),
                                positive_floor_threshold(t[0],t[horizon],e,e)])
    for lbl,t in zip(LABELS,traces):
        print(lbl,t[0],t[horizon],lower_deficit(t[0],t[horizon],350,10,10),
              first_breach(t,350,10,horizon),positive_floor_threshold(t[0],t[horizon],10,10))


if __name__=="__main__":
    write(archive_traces(Path(sys.argv[1])))
