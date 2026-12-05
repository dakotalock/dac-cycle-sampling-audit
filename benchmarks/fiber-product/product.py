"""Pooled secondary separation and dry purge bounds for the fiber case."""
from math import log, log1p, isfinite

R = 8.314462618
M_CO2 = 0.0440095


def pooled(ads_sccm, ads_min, feed_ppm, released_fraction, purge_sccm, purge_min):
    xs = (ads_sccm, ads_min, feed_ppm, released_fraction, purge_sccm, purge_min)
    if not all(isfinite(x) and x > 0 for x in xs) or feed_ppm > 1e6 or released_fraction > 1:
        raise ValueError("invalid cycle or flow")
    carbon = ads_sccm * ads_min * feed_ppm * 1e-6 * released_fraction
    inert = purge_sccm * purge_min
    return carbon, inert, carbon/(carbon+inert)


def allowable_inert(carbon, product_co2_fraction):
    if not isfinite(carbon) or carbon < 0 or not 0 < product_co2_fraction <= 1:
        raise ValueError("invalid product target")
    p = product_co2_fraction
    return carbon*(1-p)/p


def mix_term(a, b):
    """Ideal binary mixing G/RT for mol amounts a and b, zero at pure limits."""
    if a == 0 or b == 0:
        return 0.0
    return -a*log1p(b/a) - b*log1p(a/b)


def min_work_kwh_t(feed_y, product_y, co2_retention, temp_k=295.15):
    """Minimum reversible isothermal/isobaric work per tonne product CO2."""
    if not 0 < feed_y <= product_y <= 1 or not 0 < co2_retention <= 1:
        raise ValueError("invalid separation parameters")
    if not isfinite(temp_k) or temp_k <= 0:
        raise ValueError("invalid absolute temperature")
    carbon, inert = 1, (1-feed_y)/feed_y
    pc = co2_retention
    pi = allowable_inert(pc, product_y)
    # Float roundoff can otherwise create a tiny negative reject amount at equal input/output.
    ri = max(0, inert-pi)
    delta = mix_term(pc, pi) + mix_term(carbon-pc, ri) - mix_term(carbon,inert)
    return max(0, delta)*R*temp_k/(3600*M_CO2*pc)


if __name__ == '__main__':
    print('Nominal dry pooled desorption; all reported carbon assigned to pooling window.')
    for minutes in (13,15):
        co2, inert, y = pooled(1000,33,400,.68,1000,minutes)
        print(f'{minutes:>2} min: CO2={co2:.3f} standard cm3; N2={inert:.0f} standard cm3; dry CO2={y*1e6:.1f} ppm')
    co2, inert, y = pooled(1000,33,400,.68,1000,13)
    cap = allowable_inert(co2,.95)
    print(f'All CO2 at 95%: at most {cap:.3f} standard cm3 inert; {cap/1000*60:.4f} s unchanged purge')
    print(f'Minimum purge inert exclusion from product: {(1-cap/inert):.5%}')
    for keep in (.90,.95,1):
        print(f'Ideal reversible cleanup to 95%, retaining {keep:.0%} of inlet CO2: '
              f'{min_work_kwh_t(y,.95,keep):.2f} kWh/t product CO2')
    print(f'Cleanup retention ratio needed to preserve gain from 68% to 78% release: {(.68/.78):.4%}')
