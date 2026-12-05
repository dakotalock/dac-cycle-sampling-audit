"""Conditional replay of the PEI durability gate; no fitted or measured data."""
from decimal import Decimal as D, ROUND_CEILING, localcontext
from fractions import Fraction as Q

MOLAR_KG = Q('0.04401')  # same rounding as CarbonSwarm Batch 33


def economic(lifetime_yield, outside_cost, embodied=6, price=Q('9.27'), prior_net=1):
    """Per gross tonne. outside_cost includes every modeled non-sorbent cost."""
    s = 1000/(MOLAR_KG*Q(lifetime_yield))
    net = Q(prior_net)-Q(embodied)*s/1000
    gross = Q(outside_cost)+Q(price)*s
    return s, net, gross, gross/net if net>0 else None


def min_yield(outside_cost, prior_net=1, embodied=6, price=Q('9.27'),
              cost_goal=100, net_floor=Q('.8')):
    """Exact minimum mol CO2 per kg sorbent under the declared linear ledger."""
    margin = Q(cost_goal)*Q(prior_net)-Q(outside_cost)
    if margin <= 0 or Q(prior_net)<net_floor or (embodied>0 and Q(prior_net)==net_floor):
        return None
    limits = [margin/(Q(price)+Q(cost_goal)*Q(embodied)/1000)]
    if embodied>0:
        limits.append(1000*(Q(prior_net)-net_floor)/Q(embodied))
    return 1000/(MOLAR_KG*min(limits))


def block_cost(other):
    """Rook's favorable q=.7, 70% capture, zero-grid/zero-carbon-heat fixture."""
    heat_gj = (Q('112.5')/Q('.7')+205)*Q('.022722')
    elec_kwh = Q('40')+Q('78.9')+110
    return heat_gj*2+elec_kwh*Q('.03')+other


def remaining(q, retain, rate):
    """Geometric scenario at 45-digit precision; replace before q_i <= retain."""
    with localcontext() as ctx:
        ctx.prec=45
        if not (0 < retain < q and 0 < rate < 1):
            raise ValueError('need initial q > positive replacement threshold and loss in (0,1)')
        z=1-rate
        n=int(((retain/q).ln()/z.ln()).to_integral_value(rounding=ROUND_CEILING))
        while q*z**n > retain:
            n+=1
        while n>0 and q*z**(n-1) <= retain:
            n-=1
        return n, q*(1-z**n)/rate


def witness(tail_rate):
    """Two or more tails may share exactly the same first 2,000 cycles."""
    with localcontext() as ctx:
        ctx.prec=45
        q=D('.7');k=D('.000033');n=2000;cut=q/2
        retained=(1-k)**n
        earned=q*(1-retained)/k
        m, tail=remaining(q*retained,cut,D(tail_rate))
        return retained,earned,m+n,earned+tail


def endpoint_error_ceiling(observed_ratio, rate, n, side):
    """Equal hard multiplicative bounds relative to the two nominal readings.

    For pass, true endpoint ratio must be >= retention target; for fail it
    must be <= retention target. Returns None if the central reading cannot
    clear that evidence test. No implications for rates beyond the checkpoint.
    """
    if side not in ('pass','fail') or not 0<D(observed_ratio) or not 0<D(rate)<1 or n<1:
        raise ValueError('invalid endpoint rule inputs')
    with localcontext() as ctx:
        ctx.prec=45
        r=D(observed_ratio); target=(1-D(rate))**n
        margin=(r-target) if side=='pass' else (target-r)
        return margin/(r+target) if margin>=0 else None


def main():
    print('tail loss | remaining fraction at 2000 | observed mol/kg | cycles to swap | lifetime mol/kg')
    for rate in ('.000033','.0001','.001'):
        r,b,n,y=witness(rate)
        print(f'{rate:>8} | {r:.8f} | {b:.2f} | {n:6} | {y:.2f}')
    y=Q('.7')*Q('.5')/Q('.0001')
    for other in (0,50):
        s,n,g,c=economic(y,block_cost(other))
        print(f'other={other}: sorbent={float(s):.4f} kg/t; net fraction={float(n):.5f}; gross=${float(g):.2f}; net=${float(c):.2f}; required mol/kg={float(min_yield(block_cost(other))):.2f}')
    e=endpoint_error_ceiling('.95','.000033',2000,'pass')
    print(f'95% observed retention: symmetric relative hard error ceiling {e*100:.3f}% per endpoint for the prefix target')


if __name__=='__main__':
    main()
