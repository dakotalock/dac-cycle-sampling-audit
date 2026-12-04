"""Replay both Kar et al. Figure 2a numerical outlet records without resampling below the native cadence."""
import argparse
from hashlib import sha256
from math import fsum, isfinite
from pathlib import Path
from openpyxl import load_workbook

WORKBOOK_SHA="28408ed61f2f64e94a645af9ef503569337ef9a410d8daed6758b3216f821bd1"

def read_trace(path):
    if sha256(Path(path).read_bytes()).hexdigest()!=WORKBOOK_SHA:
        raise ValueError("Expected Fig 2a.xlsx from the pinned v2 archive")
    w=load_workbook(path,data_only=True,read_only=True)
    try:
        sheet=w["Fig 2a"]
        names=list(sheet.iter_rows(min_row=4,max_row=5,values_only=True))
        if names[0][0]!="Time (h)" or names[0][2]!="CO2 (ppm)" or names[1][2:4]!=("Run 1","Run 2"):
            raise ValueError("Unrecognized worksheet schema")
        rows=[]
        for row in sheet.iter_rows(min_row=7,values_only=True):
            if not any(v is not None for v in row[:4]):
                continue
            x,y,z=(row[j] for j in (0,2,3))
            if any(not isinstance(v,(int,float)) or not isfinite(v) for v in (x,y,z)):
                raise ValueError("Incomplete timestamp/outlet row")
            rows.append((float(x),float(y),float(z)))
    finally:
        w.close()
    if len(rows)<2 or any(not .00276<=v[0]-u[0]<=.00279 for u,v in zip(rows,rows[1:])):
        raise ValueError("Unexpected native spacing; don't relabel rows as seconds")
    return rows

def area(rows, col, ref, idx):
    return fsum((rows[j][0]-rows[i][0])*(ref-(rows[i][col]+rows[j][col])/2)
                for i,j in zip(idx,idx[1:]))

def phase_errors(rows,col,ref,stride):
    n=len(rows)
    base=area(rows,col,ref,range(n))
    if base<=0:
        raise ValueError("Nonpositive reference area; relative error not defined")
    out=[]
    for phase in range(stride):
        idx=[0,*range(phase or stride,n-1,stride),n-1]
        out.append(100*(area(rows,col,ref,idx)/base-1))
    return base,out

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("workbook")
    a=ap.parse_args()
    rows=read_trace(a.workbook)
    print("run,rows,duration_h,cadence_s,base_area_ppm_h,min_error_pct,max_error_pct,worst_abs_pct,ref_plus10_pct")
    for col in (1,2):
        for k in (1,3,6,12,30,60):
            base,errs=phase_errors(rows,col,400,k)
            dur=rows[-1][0]-rows[0][0]
            gain=100*(area(rows,col,410,range(len(rows)))/base-1)
            print(f"{col},{len(rows)},{dur:.5f},{k*10},{base:.6f},{min(errs):.6f},{max(errs):.6f},{max(map(abs,errs)):.6f},{gain:.6f}")

if __name__=="__main__":
    main()
