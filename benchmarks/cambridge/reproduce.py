"""Reproduce the descriptive Cambridge chamber screen from the original archive."""
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
from sys import argv
from zipfile import ZipFile

MEMBER = "Raw data/Fig. 3/Fig. 3b/DAC measurements in a sealed box.txt"
LABELS = ("uncharged, KOH-soaked", "negatively charged", "blank cloth", "positively charged")
ARCHIVE = "55d0f2644c83b4cbf55ad77a50fa9b1dfa93a459276a6c6674b50a6ec827be64"

def parse(content):
    lines=content.decode("utf-8-sig").splitlines()
    fields=lines[0].casefold()
    if not all(label in fields for label in ("uncharged","negatively charged","blank","positively charged")):
        raise ValueError("Unexpected trace header")
    traces=[{} for _ in LABELS]
    for line in lines[1:]:
        cols=line.split("\t")
        for j,t in enumerate(traces):
            a,b=(cols[2*j:2*j+2]+["",""])[:2]
            if a.strip() in {"","--"} or b.strip() in {"","--"}:
                continue
            minute=int(a)
            if minute in t:
                raise ValueError("Duplicate time")
            t[minute]=F(b)
    return traces

def screen(traces):
    horizon=min(30,*(max(t) for t in traces))
    if horizon<9:
        raise ValueError("Insufficient elapsed minutes for disjoint endpoint windows")
    first=range(5)
    last=range(horizon-4,horizon+1)
    stats=[]
    for t in traces:
        start=sum(t[k] for k in first)/5
        end=sum(t[k] for k in last)/5
        stats.append((start,end,start-end))
    contrast=stats[-1][2]-max(x[2] for x in stats[:-1])
    return horizon,stats,contrast,max(F(0),contrast/4)

if __name__=="__main__":
    archive=Path(argv[1])
    with archive.open("rb") as f:
        h=sha256()
        while block:=f.read(1024*1024):
            h.update(block)
    if h.hexdigest()!=ARCHIVE:
        raise SystemExit("Archive SHA-256 does not match the analyzed release")
    with ZipFile(archive) as z:
        item=z.read(MEMBER)
    ts=parse(item)
    horizon,stats,contrast,break_even=screen(ts)
    print("Trace SHA-256:",sha256(item).hexdigest())
    print(f"Windows: minutes 0–4 and {horizon-4}–{horizon}")
    for label,t,(start,end,decline) in zip(LABELS,ts,stats):
        print(f"{label}: n={len(t)}, t={min(t)}–{max(t)}, start={float(start):.1f}, "
              f"end={float(end):.1f}, decline={float(decline):.1f} ppm")
    print(f"Positive minus strongest control decline: {float(contrast):.1f} ppm")
    print(f"Equal independent bounded error per window to erase contrast: {float(break_even):.2f} ppm")
