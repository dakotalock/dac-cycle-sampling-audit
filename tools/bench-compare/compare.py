"""Offline matched-run DAC energy comparator. Python 3.10+, standard library."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from fractions import Fraction as F
from pathlib import Path

VERSION = '1.0'
# kg per standard mL CO2, ideal gas at 273.15 K and 101325 Pa.
CO2_KG_PER_STD_ML = F('44.0095') / (F('8.31446261815324') * F('273.15') / 101325) / 10**9
GAS = ('flow_std_ml_min', 'co2_flow_weighted_mol_pct', 'instant_purity_mol_pct')
ENERGY = ('fan_kwh_e', 'vacuum_kwh_e', 'other_kwh_e', 'heat_kwh_th')


class InputError(ValueError):
    pass


@dataclass(frozen=True)
class I:
    lo: F
    hi: F

    def __post_init__(self):
        if not 0 <= self.lo <= self.hi:
            raise InputError('expected finite nonnegative bounds, low <= high')

    def __add__(self, rhs):
        return I(self.lo+rhs.lo, self.hi+rhs.hi)

    def times(self, k):
        return I(self.lo*k, self.hi*k)

    def per(self, rhs):
        return I(self.lo/rhs.hi, self.hi/rhs.lo) if rhs.lo > 0 else None


ZERO = I(F(0), F(0))


def num(x):
    try:
        s = str(x).strip()
        if len(s) > 60 or not re.fullmatch(r'[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)', s):
            raise ValueError()
        return F(s)
    except (TypeError, ValueError, ZeroDivisionError):
        raise InputError(f'invalid numeric input: {str(x)[:40]!r}') from None


def ts(x):
    try:
        v = datetime.fromisoformat(x.replace('Z', '+00:00'))
        if v.tzinfo is None:
            raise ValueError()
        return v.astimezone(timezone.utc)
    except (AttributeError, TypeError, ValueError, OverflowError):
        raise InputError('use ISO 8601 timestamps with an explicit UTC offset') from None


def seconds(b, a):
    t = b-a
    return F(t.days*86400+t.seconds) + F(t.microseconds, 1000000)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def tiling(path, fields, start, end):
    cursor = start
    names = ['start','end']+[f'{k}_{i}' for k in fields for i in ('lo','hi')]
    with path.open(encoding='utf-8-sig', newline='') as stream:
        reader = csv.DictReader(stream, strict=True)
        if reader.fieldnames is None or sorted(reader.fieldnames) != sorted(names):
            raise InputError(f'{path.name}: required CSV columns: {", ".join(names)}')
        for index, row in enumerate(reader,2):
            try:
                if None in row or any(x is None for x in row.values()):
                    raise InputError('wrong column count')
                a,b = ts(row['start']),ts(row['end'])
                if a != cursor:
                    raise InputError(f'gap, overlap or unordered row; expected {cursor.isoformat()}')
                if not a < b <= end:
                    raise InputError('nonpositive interval or row crosses the final block boundary')
                cursor = b
                vals = {k:I(num(row[k+'_lo']),num(row[k+'_hi'])) for k in fields}
                yield a,b,vals
            except InputError as e:
                raise InputError(f'{path.name}, row {index}: {e}') from None
    if cursor != end:
        raise InputError(f'{path.name}: incomplete block, coverage ends at {cursor.isoformat()}')


def as_text(run, key):
    x = run.get(key)
    if not isinstance(x,str) or not x.strip() or '\n' in x or '\r' in x:
        raise InputError(f'{key} must be a nonempty, single-line string')
    return x.strip()


def read_run(run, folder, target, prices):
    start,end = ts(run['start']),ts(run['end'])
    if start >= end:
        raise InputError('run end must be after start')
    gas_file = folder / as_text(run,'gas_csv')
    util_file = folder / as_text(run,'utility_csv')
    total = qualifying = ZERO
    overlap_bins = rejected_bins = complete_bins = 0
    for a,b,values in tiling(gas_file,GAS,start,end):
        flow, mean, purity = (values[k] for k in GAS)
        if mean.hi > 100 or purity.hi > 100:
            raise InputError(f'{gas_file.name}: mol percent cannot exceed 100')
        lo,hi = max(mean.lo,purity.lo),min(mean.hi,purity.hi)
        if lo > hi:
            raise InputError(f'{gas_file.name}: flow-weighted purity contradicts instantaneous range')
        factor = seconds(b,a)/60/100*CO2_KG_PER_STD_ML
        mass = I(flow.lo*lo*factor,flow.hi*hi*factor)
        total += mass
        if purity.lo >= target:
            qualifying += mass
            complete_bins += 1
        elif purity.hi < target:
            rejected_bins += 1
        else:
            qualifying += I(F(0),mass.hi)
            overlap_bins += 1
    energies = dict.fromkeys(ENERGY,ZERO)
    for _,_,values in tiling(util_file,ENERGY,start,end):
        for k in ENERGY:
            energies[k] += values[k]
    electric = sum((energies[k] for k in ENERGY[:3]),ZERO)
    heat = energies[ENERGY[3]]
    hours = seconds(end,start)/3600
    cost = electric.times(prices[0])+heat.times(prices[1]) if prices else None
    return {'label':as_text(run,'label'), 'hours':hours,'start':start.isoformat(),'end':end.isoformat(),
            'co2_total_kg':total,'co2_qualified_kg':qualifying,'qualified_kg_h':qualifying.times(1/hours),
            **energies,'electric_kwh':electric,
            'electric_kwh_kg':electric.per(qualifying),'heat_kwh_kg':heat.per(qualifying),
            'energy_cost_kg':cost.per(qualifying) if cost is not None else None,
            'bins_at_spec':complete_bins,'bins_rejected':rejected_bins,'bins_uncertain':overlap_bins,
            'inputs':{str(run['gas_csv']):digest(gas_file),str(run['utility_csv']):digest(util_file)}}


def decide(b,c,keep):
    bq,cq=b['qualified_kg_h'],c['qualified_kg_h']
    if cq.hi < keep*bq.lo:
        return 'KEEP BASELINE',['Candidate throughput is below the declared floor even under favorable bounds.'],None
    if bq.lo <= 0 or cq.lo <= 0:
        note='No positive lower bound for qualifying product in one or both blocks.'
        if b['bins_uncertain'] or c['bins_uncertain']:
            note+=' Obtain tighter within-bin purity bounds or synchronized flow/purity bins around the specification.'
        else:
            note+=' Check product collection or use a matched run with measurable qualifying output.'
        return 'MEASURE AGAIN',[note],None
    utilities=('electric_kwh_kg','heat_kwh_kg')
    if any(c[k].lo > b[k].hi for k in utilities):
        return 'KEEP BASELINE',['At least one utility per kg is definitively worse under the no-worsening rule. If the other improves, that is a trade-off, not a win under this rule.'],None
    if not cq.lo < keep*bq.hi and all(c[k].hi <= b[k].lo for k in utilities) and any(c[k].hi < b[k].lo for k in utilities):
        return 'ADVANCE CANDIDATE',['Qualified throughput clears the floor; neither utility per kg worsens and at least one strictly improves under the stated bounds. Replicate before changing the process.'],None
    reasons=[]
    if cq.lo < keep*bq.hi:
        reasons.append('Tighten dry product or cycle-duration evidence: the throughput floor is not established.')
    for k,label in zip(utilities,('electrical','thermal')):
        if c[k].hi > b[k].lo:
            reasons.append(f'Tighten {label} metering and/or qualified dry product: non-worsening is unresolved.')
    if not reasons:
        reasons.append('No strict improvement established. This can also be an exact tie.')
    floors=[keep*bq.hi*c['hours']]
    for raw,metric in (('electric_kwh','electric_kwh_kg'),('heat_kwh_th','heat_kwh_kg')):
        if b[metric].lo > 0:
            floors.append(c[raw].hi/b[metric].lo)
        elif c[raw].hi > 0:
            return 'MEASURE AGAIN',reasons+['Baseline can use zero of a utility; a mass bound alone cannot resolve that comparison.'],None
    return 'MEASURE AGAIN',reasons,max(floors)


def compare(path):
    config=json.loads(path.read_text(encoding='utf-8-sig'), parse_float=str)
    if config.get('schema') != 'carbon-lab-pair-1':
        raise InputError('expected schema carbon-lab-pair-1')
    mode=as_text(config,'evidence')
    if mode not in ('synthetic','lab'):
        raise InputError('evidence must be synthetic or lab')
    rig=as_text(config,'rig')
    boundary=as_text(config,'boundary')
    intervention=as_text(config,'intervention')
    target=num(config['purity_target_mol_pct'])
    keep=num(config['minimum_candidate_throughput_fraction'])
    if not 0 < target <= 100 or not 0 < keep <= 1:
        raise InputError('purity in (0,100]; throughput fraction in (0,1]')
    tariff=config.get('prices')
    currency=as_text(tariff,'currency') if tariff is not None else None
    prices=(num(tariff['per_kwh_e']),num(tariff['per_kwh_th'])) if tariff is not None else None
    if prices is not None and min(prices)<0:
        raise InputError('tariffs must be nonnegative')
    if mode=='lab':
        if config.get('matched_blocks_attested') is not True:
            raise InputError('lab comparison requires explicit matched_blocks_attested=true')
        validation={k:as_text(config,k) for k in ('match_basis','clock_basis','uncertainty_basis')}
    else:
        validation={}
    b=read_run(config['baseline'],path.parent,target,prices)
    c=read_run(config['candidate'],path.parent,target,prices)
    if max(b['start'],c['start']) < min(b['end'],c['end']):
        raise InputError('same-rig comparison requires nonoverlapping run windows')
    if b['inputs']==c['inputs']:
        raise InputError('baseline and candidate must not reuse identical input pairs')
    outcome,reason,needed=decide(b,c,keep)
    return dict(version=VERSION,evidence=mode,rig=rig,boundary=boundary,intervention=intervention,
                purity_target_mol_pct=target,minimum_candidate_throughput_fraction=keep,
                currency=currency,prices=prices,validation=validation,baseline=b,candidate=c,
                outcome=outcome,reasons=reason,candidate_qualified_mass_floor_kg=needed,
                manifest_sha256=digest(path))


def dec(v, upper=False):
    scaled=v*10**9
    value=-((-scaled.numerator)//scaled.denominator) if upper else scaled.numerator//scaled.denominator
    return f'{value//10**9}.{value%10**9:09d}'


def show(i):
    return f'[{dec(i.lo)}, {dec(i.hi,True)}]' if i is not None else 'not bounded'


def encode(x):
    if isinstance(x,I):
        return {'low':str(x.lo),'high':str(x.hi)}
    if isinstance(x,F):
        return str(x)
    raise TypeError(type(x).__name__)


def markdown(r):
    b,c=r['baseline'],r['candidate']
    lines=['# DAC bench comparison', '',
           ('**SYNTHETIC DEMO. No measured lab result.**' if r['evidence']=='synthetic'
            else '**Lab inputs supplied by the operator. Instrument bounds and matching are not independently verified.**'),
           '',f"Rig: {r['rig']}  ",f"Boundary: {r['boundary']}  ",f"Change: {r['intervention']}  ",
           f"Purity target: {float(r['purity_target_mol_pct']):.6g} mol%; throughput floor: {float(r['minimum_candidate_throughput_fraction']):.1%} of baseline.",
           '',f"## {r['outcome']}",'',*('- '+s for s in r['reasons']),'',
           '| Metric | Baseline | Candidate |','|---|---:|---:|']
    for k,label in [('co2_total_kg','CO₂ arriving at product measurement boundary (kg)'),
                    ('co2_qualified_kg','Qualifying dry CO₂ (kg)'),('qualified_kg_h','Qualified throughput (kg/hour)'),
                    ('electric_kwh','Electricity, block total (kWhₑ)'),('heat_kwh_th','Heat, block total (kWhₜₕ)'),
                    ('electric_kwh_kg','Electricity / qualified CO₂ (kWhₑ/kg)'),('heat_kwh_kg','Heat / qualified CO₂ (kWhₜₕ/kg)')]:
        lines.append(f'| {label} | {show(b[k])} | {show(c[k])} |')
    if r['prices'] is not None:
        lines.append(f"| Energy-only cost ({r['currency']}/kg) | {show(b['energy_cost_kg'])} | {show(c['energy_cost_kg'])} |")
    lines.append(f"| Purity-crossing bins (uncertain) | {b['bins_uncertain']} | {c['bins_uncertain']} |")
    if r['candidate_qualified_mass_floor_kg'] is not None:
        f=r['candidate_qualified_mass_floor_kg']
        lines.extend(['',f'If energy bounds stay fixed, a candidate qualifying mass lower bound of at least {dec(f,True)} kg would meet the throughput and non-worsening gates; strict improvement still requires one strictly better utility.'])
    lines.extend(['','One pair supports only a conditional run comparison. This report does not certify a causal improvement, sorbent lifetime, net removal or full capture cost.','','## Replay',
                  f"Comparator {VERSION}. Manifest SHA-256: `{r['manifest_sha256']}`."])
    for name,run in [('Baseline',b),('Candidate',c)]:
        lines.append(f"- {name} ({run['label']}): {run['start']} to {run['end']}")
        for filename,h in run['inputs'].items():
            lines.append(f'  - `{filename}`: `{h}`')
    for k,v in r['validation'].items():
        lines.append(f'- {k}: {v}')
    return '\n'.join(lines)+'\n'


def main(argv=None):
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('manifest',type=Path)
    ap.add_argument('--format',choices=('markdown','json'),default='markdown')
    args=ap.parse_args(argv)
    try:
        r=compare(args.manifest)
        print(json.dumps(r,default=encode,indent=2) if args.format=='json' else markdown(r),end='\n' if args.format=='json' else '')
    except (InputError,ValueError,TypeError,AttributeError,KeyError,OSError,csv.Error) as e:
        print(f'INPUT REJECTED; NO VERDICT: {e}',file=sys.stderr)
        return 2
    return 0


if __name__=='__main__':
    sys.exit(main())
