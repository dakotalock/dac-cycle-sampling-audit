"""Exact conditional TVS ledger; all calculations normalized to a reference block."""

from dataclasses import dataclass
from fractions import Fraction as Q
import csv
import sys


def thermal_kwh_per_tonne(kj_per_mol):
    """CO2 molar mass 44.01 g/mol; 1 kWh = 3600 kJ."""
    return Q(kj_per_mol) * 1_000_000 / (Q('44.01') * 3600)


@dataclass(frozen=True)
class Ledger:
    # Operating emissions at reference productivity (kg CO2 per reference tonne).
    energy: Q
    # Kg CO2 per reference-tonne block; independent of product within the block.
    overhead: Q
    # Fraction of the reference operating emissions that does not scale with product.
    fixed_share: Q
    # Fraction of pre-compression product, atmospheric at origin, retained at horizon.
    retention: Q
    # Product-scaled downstream emissions, kg CO2 per kg product.
    product_cost: Q

    def __post_init__(self):
        if min(self.energy, self.overhead, self.product_cost) < 0:
            raise ValueError('emissions cannot be negative')
        if not (0 <= self.fixed_share <= 1 and 0 <= self.retention <= 1):
            raise ValueError('fractions must be in [0, 1]')

    def slope(self):
        return 1000 * (self.retention - self.product_cost) - self.energy * (1 - self.fixed_share)

    def burden(self):
        return self.overhead + self.energy * self.fixed_share

    def net(self, delivered_fraction):
        """Kg net CO2 for product x times reference; strict pass is net > 0."""
        x = Q(delivered_fraction)
        if not 0 <= x <= 1:
            raise ValueError('this stress test uses delivery fractions in [0, 1]')
        return x * self.slope() - self.burden()

    def break_even(self):
        """Equality threshold, possibly >1; None means no positive slope."""
        return self.burden() / self.slope() if self.slope() > 0 else None


def verdict(ledgers, x_low, x_high):
    """Sharp range over a finite set of coherent scenarios × a closed x interval."""
    lo, hi = Q(x_low), Q(x_high)
    scenarios = tuple(ledgers)
    if not (0 <= lo <= hi <= 1) or not scenarios:
        raise ValueError('need an ordered delivery interval in [0,1] and >=1 ledger')
    values = [s.net(x) for s in scenarios for x in (lo, hi)]
    lower, upper = min(values), max(values)
    return lower, upper, 'positive' if lower > 0 else 'nonpositive' if upper <= 0 else 'unresolved'


def scenario(rh, fan, route, share=1, overhead=100):
    """Source-conditioned sensitivity fixture, not plant measurements."""
    q_heat = thermal_kwh_per_tonne({20: 493, 80: 639}[rh])
    vacuum = thermal_kwh_per_tonne('12.5')
    grid = Q('0.445')  # kg CO2 per kWh electric, IEA 2025 report's 2024 value
    # IPCC natural gas 56,100 kg/TJ = 0.20196 kg/kWh fuel; 90% delivery assumption.
    gas_heat = Q(56_100) * Q('0.0000036') / Q('0.90')
    heat = {'gas': gas_heat*q_heat, 'heat-pump': grid*q_heat/3}[route]
    return Ledger(heat+grid*(fan+vacuum), Q(overhead), Q(share),
                  Q('0.99'), 110 * grid / 1000)


def sweep(out):
    rows = csv.writer(out, lineterminator='\n')
    rows.writerow(('RH_percent','fan_kWh_ref','heat_route','fixed_share','overhead_kg_ref',
                   'operating_kg_ref','break_even_product_fraction','net_at_90pct_kg_ref','net_at_100pct_kg_ref'))
    for rh in (20, 80):
        for fan in (150, 300):
            for route in ('gas', 'heat-pump'):
                for share in (0, Q(1,2), 1):
                    for overhead in (0, 100):
                        l = scenario(rh, fan, route, share, overhead)
                        f = l.break_even()
                        rows.writerow((rh,fan,route,float(share),overhead,f'{float(l.energy):.4f}',
                                       '' if f is None else f'{float(f):.6f}',
                                       f'{float(l.net("0.9")):.4f}', f'{float(l.net(1)):.4f}'))


if __name__ == '__main__':
    sweep(sys.stdout)
