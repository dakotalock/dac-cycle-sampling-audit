"""Read published Fig. S5b/S7b raster curves, not instrument log data."""
from bisect import bisect_right
from hashlib import sha256
from pathlib import Path
from statistics import median
import json
import sys

COLORS = {'PEI50':(0,192,144), 'TEPA50':(192,0,192)}
# Zero-time x, 50-min division in pixels, top/bottom chart edges, analysis end.
PANELS = {'S5b':(4,147,157.5,639,1158,200),
          'S7b':(6,130,109.5,630,1133,300)}
SHA = 'fb26b91de599bc605446f3465cdccd18a0822c70036a0c30f90b74713a876bcf'


def interp(points, x):
    i = bisect_right(points, x, key=lambda p:p[0])
    if i==len(points) and x==points[-1][0]:
        return points[-1][1]
    if not 0<i<len(points):
        raise ValueError('interpolation outside digitized data')
    a,b=points[i-1:i+1]
    return a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0])


def read_panel(doc, panel, name):
    import fitz
    pg,x0,scale,top,bot,end=PANELS[panel]
    raw=fitz.Pixmap(doc,doc[pg].get_images(full=True)[0][0])
    w=raw.width
    rows=raw.samples
    n=raw.n
    assert n>=3
    gas,mass=[],[]
    for px in range(x0+round(3*scale/50), min(w-1, round(x0+(end+15)*scale/50))):
        t=(px-x0)*50/scale
        match=[py for py in range(top+44,bot+2)
               if tuple(rows[(py*w+px)*n:(py*w+px)*n+3])==COLORS[name]]
        # Colored legend swatches are between x=149 and 211. At these early
        # times mass is near 100%, above the swatches; gas is near chart floor
        # after the deliberately excluded switch transient.
        if panel == 'S5b' and name == 'TEPA50':
            split=interp([(0,950),(120,950),(130,958),(140,980),(150,1018),
                          (160,1050),(175,1090),(230,1090)],t)
        else:
            split=985 if panel=='S5b' else 1000
        g=[p for p in match if p>split]
        m=[p for p in match if p< (top+150 if px<220 else split)]
        # PEI gas is sometimes hidden by the other trace at the axis.
        # Fill only in the visually flat tail, never under a peak.
        if not g and name=='PEI50' and t >= (190 if panel=='S5b' else 272):
            g=[bot]
        if g: gas.append((t,400*(bot-median(g))/(bot-top)))
        if m: mass.append((t,102-14*(median(m)-top)/(bot-top)))
    if max(b[0]-a[0] for a,b in zip(gas,gas[1:]))>5:
        raise ValueError('CO2 trace has a large gap')
    if max(b[0]-a[0] for a,b in zip(mass,mass[1:]))>5:
        raise ValueError('mass trace has a large gap')
    return gas,mass


def crossing(points, q):
    for (ta,ya),(tb,yb) in zip(points,points[1:]):
        if ya<q<=yb:
            return ta+(tb-ta)*(q-ya)/(yb-ya)
    raise ValueError('no crossing')


def summarize(gas, mass, start,end,offset=0):
    t=sorted({float(start),float(end),60.,120.,150.,175.}
             |{x for x,_ in gas+mass if start<x<end})
    t=[x for x in t if start<=x<=end]
    c=[max(0.,interp(gas,x)-offset) for x in t]
    area=[0.]
    for i in range(1,len(t)):
        area.append(area[-1]+(c[i]+c[i-1])/2*(t[i]-t[i-1]))
    m=[interp(mass,x) for x in t]
    dm=m[0]-m[-1]
    if min(dm,area[-1])<=0: raise ValueError('nonpositive loss or signal')
    cg=list(zip(t,[x/area[-1] for x in area]))
    mg=list(zip(t,[(m[0]-x)/dm for x in m]))
    qg=[crossing(cg,q) for q in (.25,.5,.75)]
    qm=[crossing(mg,q) for q in (.25,.5,.75)]
    return {'mass_loss_percentage_points':dm,'gas_area_ppm_min':area[-1],
            'gas_fractions_60_120_150':[interp(cg,x) for x in (60,120,150)],
            'mass_fractions_60_120_150':[interp(mg,x) for x in (60,120,150)],
            'gas_T25_T50_T75':qg, 'mass_T25_T50_T75':qm,
            'gas_minus_mass_quantile_min':[a-b for a,b in zip(qg,qm)],
            'max_mass_gain_above_start_pp':max(m)-m[0]}


def rounded(obj):
    if isinstance(obj,float): return round(obj,4)
    if isinstance(obj,list): return [rounded(x) for x in obj]
    if isinstance(obj,dict): return {k:rounded(v) for k,v in obj.items()}
    return obj


def main(path):
    import fitz
    if sha256(path.read_bytes()).hexdigest()!=SHA: raise ValueError('unexpected PDF digest')
    doc=fitz.open(path)
    out={}
    for p,(_,_,_,_,_,end) in PANELS.items():
        for k in COLORS:
            curves=read_panel(doc,p,k)
            nominal=summarize(*curves,10,end)
            sensitivity=[summarize(*curves,start,end+change,bias)
                         for start in (5,10,15) for change in (-10,0,10)
                         for bias in (-2,0,2)]
            out[p+'_'+k]={'nominal':nominal,'sensitivity':{
                'T50_gap_min':span(s['gas_minus_mass_quantile_min'][1] for s in sensitivity),
                'mass_minus_gas_150_fraction':span(s['mass_fractions_60_120_150'][2]-
                    s['gas_fractions_60_120_150'][2] for s in sensitivity),
                'mass_gain_pp':span(s['max_mass_gain_above_start_pp'] for s in sensitivity)}}
    return rounded(out)


def span(xs):
    a=list(xs)
    return [min(a),max(a)]


if __name__=='__main__':
    print(json.dumps(main(Path(sys.argv[1])),indent=2))
