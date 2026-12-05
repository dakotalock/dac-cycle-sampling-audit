"""Replay workbook versus rendered-panel purity timing; never certify yield."""
import argparse
from fractions import Fraction as Q
import hashlib
from pathlib import Path
from openpyxl import load_workbook
from PIL import Image

SOURCES = {
 'vpd.xlsx': ('https://static-content.springer.com/esm/art%3A10.1038%2Fs41467-024-53961-4/MediaObjects/41467_2024_53961_MOESM6_ESM.xlsx',
              'f92bc34e34a0572fa8a1519ca75cdf12daa4cccfd4223ac8556d514ded6bc942'),
 'fig3.png': ('https://media.springernature.com/lw1200/springer-static/image/art%3A10.1038%2Fs41467-024-53961-4/MediaObjects/41467_2024_53961_Fig3_HTML.png',
              '1690a4076de6a3dc1e2d6d77a1a2bfb686456afb0c20f1533118c0be838ab3fe'),
 'esa.xlsx': ('https://static-content.springer.com/esm/art%3A10.1038%2Fs41467-026-75916-7/MediaObjects/41467_2026_75916_MOESM3_ESM.xlsx',
              'f56471dc302b02c9cb10da3bdb25bf4867bc78bb453826a775a2d9163679170e')
}


def source(folder,name):
    p=folder/name
    if hashlib.sha256(p.read_bytes()).hexdigest()!=SOURCES[name][1]:
        raise ValueError(f'{name} differs from the pinned source')
    return p


def series(rows,k):
    return [(Q(str(row[k])),Q(str(row[k+1]))) for row in rows
            if isinstance(row[k],(int,float)) and isinstance(row[k+1],(int,float))]


def crossing(p,threshold):
    crossed=[a+(b-a)*(threshold-v)/(w-v)
             for (a,v),(b,w) in zip(p,p[1:]) if (v<threshold<=w) or (w<threshold<=v)]
    if len(crossed)!=1:
        raise ValueError('expected one crossing in the pinned figure')
    return crossed[0]


def interp(v,t):
    for (a,x),(b,y) in zip(v,v[1:]):
        if a<=t<=b:
            return x+(y-x)*(t-a)/(b-a)
    raise ValueError('do not extrapolate the plotted volume')


def raster_time_band(p):
    im=Image.open(p).convert('RGB').crop((350,320,820,620))
    # Fig. 3d in this exact rendering: x=94 at 0 min, 368 at 40 min.
    # Purity axis y≈30 at 100%, y≈258 at 0%; y40–43 brackets 95%.
    pixels=[]
    for y in range(40,44):
        for x in range(190,245):
            r,g,b=im.getpixel((x,y))
            if r>150 and 5*r>8*max(g,b):
                pixels.append(x)
    if not pixels:
        raise ValueError('no red stroke in the specified raster band')
    return tuple(Q((x-94)*40,368-94) for x in (min(pixels),max(pixels)))


def report(folder):
    w=load_workbook(source(folder,'vpd.xlsx'),read_only=True,data_only=True)
    rows=list(w['Fig. 3d'].values)
    p=series(rows,0)
    traces=[series(rows,k) for k in (3,5,7,9,11)]
    k=crossing(p,95)
    low,high=raster_time_band(source(folder,'fig3.png'))
    print(f'VPD: {len(p)} purity samples; volumes with {tuple(map(len,traces))} samples.')
    print(f'95% timing: worksheet {float(k):.3f} min, raster {float(low):.2f}–{float(high):.2f} min (approximate).')
    print('Volume trace | final mL | extra mL routed away, worksheet versus raster timing')
    for j,v in enumerate(traces,1):
        a,b=interp(v,k)-interp(v,high),interp(v,k)-interp(v,low)
        print(f'{j} | {float(v[-1][1]):.0f} | {float(a):.1f}–{float(b):.1f}')
    w=load_workbook(source(folder,'esa.xlsx'),read_only=True,data_only=True)
    c=dict(series(list(w['Figure 4'].values),35))
    print(f'ESA: {len(c)} plotted indices; first 100 consecutive, then 110–500 by tens.')
    print(f'ESA worksheet 1/100/500 uptake: {float(c[1]):.2f}/{float(c[100]):.2f}/{float(c[500]):.2f} mmol/g.')
    print(f'ESA worksheet 1→100 endpoint decline: {float(100*(1-c[100]/c[1])):.3f}%.')
    print('Neither workbook certifies cycle-level qualified product.')


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('folder',type=Path,nargs='?')
    ap.add_argument('--sources',action='store_true')
    args=ap.parse_args()
    if args.sources:
        for name,(url,sha) in SOURCES.items():
            print(name,sha,url)
    elif args.folder is not None:
        report(args.folder)
    else:
        ap.error('supply a folder or --sources')
