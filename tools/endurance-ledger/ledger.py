"""Exact, offline endurance-run accounting without fitting a wear curve."""

from __future__ import annotations
import argparse
import csv
from dataclasses import dataclass
from fractions import Fraction as Q
import hashlib
import json
from pathlib import Path
import re
import sys


class InputError(ValueError):
    pass


@dataclass(frozen=True)
class Bounds:
    lo: Q
    hi: Q | None

    def __post_init__(self):
        if self.lo < 0 or self.hi is not None and self.hi < self.lo:
            raise InputError('expected 0 <= low <= high')


@dataclass(frozen=True)
class Cycle:
    index: int
    kind: str
    pre: Bounds
    product: Bounds
    pre_missing: bool = False
    product_missing: bool = False


def number(x):
    # Limit representation to make decimal parsing exact and predictable.
    s = str(x).strip()
    if len(s)>60 or not re.fullmatch(r'(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)',s):
        raise InputError(f'need a nonnegative decimal, got {s[:40]!r}')
    return Q(s)


def pair(lo,hi,*,missing_hi=None):
    if lo.strip()=='' and hi.strip()=='':
        return Bounds(Q(0),missing_hi),True
    if lo.strip()=='' or hi.strip()=='':
        raise InputError('both endpoints are required, or leave both blank')
    return Bounds(number(lo),number(hi)),False


COLUMNS=('cycle','kind','pre_capacity_mol_lo','pre_capacity_mol_hi',
         'qualified_mol_lo','qualified_mol_hi')


def read_cycles(path, product_cap):
    with path.open(encoding='utf-8-sig',newline='') as f:
        reader=csv.DictReader(f,strict=True)
        if reader.fieldnames is None or sorted(reader.fieldnames)!=sorted(COLUMNS):
            raise InputError('unexpected CSV header; see the documented example')
        rows=[]
        for i,row in enumerate(reader,1):
            try:
                if None in row or any(v is None for v in row.values()):
                    raise InputError('wrong column count')
                if row['cycle'] != str(i):
                    raise InputError(f'expected cycle {i}; enter explicit rows for missing measurements')
                kind=row['kind']
                if kind not in ('run','checkpoint') or rows and rows[-1].kind=='checkpoint':
                    raise InputError('only a terminal row may be a checkpoint')
                pre,pm=pair(row['pre_capacity_mol_lo'],row['pre_capacity_mol_hi'])
                if kind=='checkpoint':
                    if row['qualified_mol_lo'].strip() or row['qualified_mol_hi'].strip() or pm:
                        raise InputError('terminal checkpoint needs capacity bounds but no production')
                    product,dm=Bounds(Q(0),Q(0)),False
                else:
                    product,dm=pair(row['qualified_mol_lo'],row['qualified_mol_hi'],missing_hi=product_cap)
                rows.append(Cycle(i,kind,pre,product,pm,dm))
            except InputError as e:
                raise InputError(f'{path.name}, line {i+1}: {e}') from None
        return rows


def summation(rows):
    low=Q(0)
    high=Q(0)
    for row in rows:
        low+=row.product.lo
        high=high+row.product.hi if high is not None and row.product.hi is not None else None
    return Bounds(low,high)


def normalized(total,mass):
    if mass.lo <= 0 or mass.hi is None:
        raise InputError('require a finite, strictly positive initial dry sorbent mass interval')
    return Bounds(total.lo/mass.hi,total.hi/mass.lo if total.hi is not None else None)


def classify(bounds,target):
    if bounds.lo>=target:
        return 'MEETS YIELD GATE'
    if bounds.hi is not None and bounds.hi<target:
        return 'BELOW YIELD GATE'
    return 'UNRESOLVED'


def analyze(rows,mass,retired,retention,target):
    if not rows or rows[0].kind!='run' or rows[0].pre.lo<=0 or rows[0].pre.hi is None:
        raise InputError('cycle 1 must be an executed cycle with positive measured reference capacity bounds')
    if not 0<retention<1 or target<=0:
        raise InputError('replacement retention must lie in (0,1); target must be positive')
    ref=rows[0].pre
    low_threshold,high_threshold=retention*ref.lo,retention*ref.hi
    # The baseline is the same latent variable as cycle one's pre-capacity;
    # it cannot be at or below retention times itself.
    earliest=next((r.index for r in rows[1:] if r.pre.lo<=high_threshold),None)
    forced=next((r.index for r in rows[1:] if r.pre.hi is not None and r.pre.hi<=low_threshold),None)
    lower_prefix=summation(rows[:earliest-1] if earliest is not None else rows).lo
    upper_prefix=summation(rows[:forced-1] if forced is not None else rows).hi
    # If not forced by the recorded data, do not impose a future capacity curve.
    policy=normalized(Bounds(lower_prefix,upper_prefix if forced is not None else None),mass)
    policy_prefix=normalized(Bounds(lower_prefix,upper_prefix),mass)
    actual_prefix=normalized(summation(rows),mass)
    actual=Bounds(actual_prefix.lo,actual_prefix.hi if retired else None)
    return dict(
        recorded_run_cycles=sum(r.kind=='run' for r in rows),
        missing_product=[r.index for r in rows if r.product_missing],
        missing_pre_capacity=[r.index for r in rows if r.pre_missing],
        actual_prefix=actual_prefix,actual_lifetime=actual,
        actual_decision=classify(actual,target),
        policy_prefix=policy_prefix,policy_lifetime=policy,
        policy_decision=classify(policy,target),
        earliest_possible_stop_before_cycle=earliest,
        latest_forced_stop_before_cycle=forced,
        threshold_mol=Bounds(low_threshold,high_threshold),
        target=target)


def stringify(x):
    if isinstance(x,Q):
        return str(x)
    if isinstance(x,Bounds):
        return {'low':str(x.lo),'high':str(x.hi) if x.hi is not None else None}
    raise TypeError(type(x).__name__)


def tag(manifest,key):
    v=manifest.get(key)
    if not isinstance(v,str) or not v.strip() or '\n' in v or '\r' in v:
        raise InputError(f'{key} needs a single-line description')
    return v.strip()


def run(path):
    config=json.loads(path.read_text(encoding='utf-8-sig'),parse_float=str)
    if config['schema']!='dac-endurance-1':
        raise InputError('expected schema dac-endurance-1')
    evidence=config['evidence']
    if evidence not in ('synthetic','lab') or config['state'] not in ('ongoing','retired'):
        raise InputError('invalid evidence type or state')
    if evidence=='lab':
        meta={k:tag(config,k) for k in ('formulation','mass_basis','product_spec','uncertainty_basis','economic_gate_basis')}
    else:
        meta={}
    if config['state']=='retired':
        meta['retirement_reason']=tag(config,'retirement_reason')
    cap=number(config['missing_product_cap_mol']) if 'missing_product_cap_mol' in config else None
    if cap is not None:
        meta['missing_product_cap_basis']=tag(config,'missing_product_cap_basis')
    lab_file=path.parent/tag(config,'cycles_csv')
    r=analyze(read_cycles(lab_file,cap),
              Bounds(number(config['mass_kg_lo']),number(config['mass_kg_hi'])),
              config['state']=='retired',number(config['retention_cutoff']),
              number(config['target_mol_per_kg']))
    return dict(r,evidence=evidence,state=config['state'],cartridge=tag(config,'cartridge'),
                meta=meta,manifest_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                cycles_csv_sha256=hashlib.sha256(lab_file.read_bytes()).hexdigest())


def view(z, upper=False):
    n=z*1000
    k=-((-n.numerator)//n.denominator) if upper else n.numerator//n.denominator
    return f'{k//1000}.{k%1000:03d}'


def display(b):
    return '['+view(b.lo)+', '+(view(b.hi,True) if b.hi is not None else 'not bounded')+']'


def markdown(r):
    return '\n'.join([
        '# DAC endurance ledger', '',
        '**SYNTHETIC EXAMPLE — not measured.**' if r['evidence']=='synthetic' else
        '**Lab-supplied bounds and specification; not independently verified.**', '',
        f"Cartridge: {r['cartridge']}. Operator state: {r['state']}. Recorded executed cycles: {r['recorded_run_cycles']}.",
        f"Yield target: {float(r['target']):.6g} qualified mol CO₂ per initial dry kg.",
        '', '| Question | Recorded-prefix bounds, mol/kg | Lifetime bounds, mol/kg | Decision |',
        '|---|---:|---:|---|',
        f"| What did the cartridge actually deliver? | {display(r['actual_prefix'])} | {display(r['actual_lifetime'])} | {r['actual_decision']} |",
        f"| What could it deliver before the declared capacity cutoff? | {display(r['policy_prefix'])} | {display(r['policy_lifetime'])} | {r['policy_decision']} |",
        '',f"Earliest possible cutoff is before cycle {r['earliest_possible_stop_before_cycle'] or 'not seen'}. "
        f"Latest forced cutoff is before cycle {r['latest_forced_stop_before_cycle'] or 'not seen'}.",
        f"Missing qualified product measurements: {r['missing_product'] or 'none'}. Missing pre-cycle capacity: {r['missing_pre_capacity'] or 'none'}.",
        'If no cycle forces the policy cutoff, the policy lifetime upper bound remains open, even if the operator retired the cartridge for another reason.',
        'Passing this cumulative yield target does not certify net removal, durability beyond the evidence, or a price.',
        '', '## Replay',
        *[f'- {k}: {v}' for k,v in r['meta'].items()],
        f"- Manifest SHA-256: `{r['manifest_sha256']}`.",
        f"- CSV SHA-256: `{r['cycles_csv_sha256']}`.",''])


def main(argv=None):
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('manifest',type=Path)
    ap.add_argument('--format',choices=('markdown','json'),default='markdown')
    args=ap.parse_args(argv)
    try:
        r=run(args.manifest)
        print(json.dumps(r,default=stringify,indent=2) if args.format=='json' else markdown(r),
              end='\n' if args.format=='json' else '')
    except (ValueError,KeyError,TypeError,AttributeError,OSError,csv.Error) as e:
        print(f'INPUT REJECTED; NO VERDICT: {e}',file=sys.stderr)
        return 2
    return 0


if __name__=='__main__':
    sys.exit(main())
