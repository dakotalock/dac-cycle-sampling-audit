"""Optional extraction from authors' ChemRxiv v1 PDF (Poppler + Pillow)."""
import csv
from hashlib import sha256
from pathlib import Path
from statistics import median
import subprocess
import sys
from tempfile import TemporaryDirectory
from PIL import Image

DIGEST="a6dd41ea731c34790a412190ffe9036b27c022cc80a12993f5d6c7b9e2573ae6"
# Pixel axes manually read at 150 DPI, Figure 9 page 14.
PANELS={"dry":(203.9,576.0,162.5,472.0),
        "humid":(685.0,1052.8,164.5,470.0)}


def rows(img):
    p=img.convert("RGB").load()
    for arm,(x0,x30,top,base) in PANELS.items():
        for k in range(1,31):
            x=round(x0+(x30-x0)*k/30)
            def blue(rgb):
                r,g,b=rgb
                return b>185 and b>g+65 and b>r+65
            hit=[iy for ix in range(x-3,x+4) for iy in range(200,390) if blue(p[ix,iy])]
            if not hit or max(hit)-min(hit)>12:
                raise ValueError(f"ambiguous marker: {arm} {k}")
            yy=median(hit)
            yield arm,k,yy,f"{1.2*(base-yy)/(base-top):.4f}"


if __name__=="__main__":
    src=Path(sys.argv[1]).resolve()
    if sha256(src.read_bytes()).hexdigest()!=DIGEST:
        raise ValueError("source hash mismatch")
    with TemporaryDirectory() as d:
        out=str(Path(d)/"fig")
        subprocess.run(["pdftoppm","-f","14","-l","14","-r","150","-png",str(src),out],
                       check=True,stderr=subprocess.DEVNULL)
        data=list(rows(Image.open(out+"-14.png")))
    with open("curves.csv","w",newline="") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(("regime","cycle","marker_y_px","uptake_mmol_g"))
        w.writerows(data)
