"""Phase sweep of published lab outlet curves (not an uptake calibration)."""
import hashlib
import sys
from pathlib import Path

SOURCE_SHA = "a34adab01f037461f92c02b9fefaa579bf49578befc4777d7742a8e0b691daf6"


def area(y, grid, inlet):
    return sum((j-i)*(2*inlet-y[i]-y[j])/2
               for i,j in zip(grid,grid[1:]))


def max_phase_error(y, cadence, inlet):
    n = len(y)
    if n < 2 or cadence < 1 or area(y, range(n), inlet) == 0:
        raise ValueError("need a nonzero integral and a positive cadence")
    ref = area(y, range(n), inlet)
    return max(abs(area(y, sorted({0,n-1,*range(p,n,cadence)}), inlet)-ref)
               / abs(ref) for p in range(cadence))


def main(path):
    from openpyxl import load_workbook
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != SOURCE_SHA:
        raise ValueError("unexpected source hash")
    w=load_workbook(path, read_only=True, data_only=True)
    rows=list(w['Fig3a'].iter_rows(min_row=2, max_row=1801, values_only=True))
    if len(rows)!=1800 or not all(abs(x[0]*60-i)<.001 for i,x in enumerate(rows,1)):
        raise ValueError("unexpected one-second plot grid")
    print("RH,deficit_ppm_s,max_10s_pct,max_60s_pct,max_600s_pct,shift_10ppm_pct")
    for c,rh in enumerate((0,25,50,75),1):
        y=[row[c] for row in rows]
        ref=area(y,range(len(y)),400)
        errors=[100*max_phase_error(y,k,400) for k in (10,60,600)]
        print(f"{rh},{ref:.3f},"+",".join(f"{v:.4f}" for v in errors)
              +f",{100*10*(len(y)-1)/abs(ref):.3f}")


if __name__=="__main__":
    main(sys.argv[1])
