"""Reproduce a purge-free lab benchmark from published summary numbers."""
from fractions import Fraction as F

MOLAR_VOLUME_NL = F("22.414")  # 0 C, 1 atm; stated audit conversion
CO2_KG_PER_MOL = F("0.0440095")


def feed_mmol(flow_nl_min, minutes, ppm, volume=MOLAR_VOLUME_NL):
    q,t,y,v = map(F,(flow_nl_min,minutes,ppm,volume))
    if not min(q,t,v)>0 or not 0<y<=10**6:
        raise ValueError("invalid feed")
    return q*t*y/(1000*v)


def feed_release_range(mass_g, loading, flow_nl_min, minutes, ppm_low, ppm_high,
                       volume=MOLAR_VOLUME_NL):
    a,b=map(F,(ppm_low,ppm_high))
    m,l=map(F,(mass_g,loading))
    if a>b or min(m,l)<=0:
        raise ValueError("invalid feed bounds or release")
    release=m*l
    return (release/feed_mmol(flow_nl_min,minutes,b,volume),
            release/feed_mmol(flow_nl_min,minutes,a,volume))


def kwh_per_t(kj_per_mol):
    e=F(kj_per_mol)
    if e<0:
        raise ValueError("negative energy")
    return e/(F("3.6")*CO2_KG_PER_MOL)


if __name__=="__main__":
    print("Wurzbacher et al. multicycle summary; reconstructed normal-flow feed, not a paired measurement")
    for v in ("22.414","22.711"):
        lo,hi=feed_release_range(10,".421",4,300,400,510,v)
        print(f"  gas reference {v} L/mol: {float(lo):.2%}–{float(hi):.2%} feed-to-release")
    print(f"  reported desorbed/adsorbed summary ratio: {float(F(421,415)):.3%} (not capped or corrected)")
    print(f"  schedule-only productivity upper estimate: {float(F('.421')/6):.4f} mmol/g/h")
    for q in (493,538,639,640):
        print(f"  {q} kJ/mol: {float(kwh_per_t(q)):.1f} kWh-thermal/t released")
    print(f"  12.5 kJ/mol: {float(kwh_per_t('12.5')):.1f} kWh-mechanical/t released (source estimate)")
    for rh,load,qdes,heat in [(20,".39",205,493),(80,".65",434,639)]:
        release=F(load)*10
        print(f"  20 C {rh}% RH: {float(release):.2f} mmol released; {float(release*heat):.1f} J/cycle modeled heat; "
              f"{float(F(qdes,heat)):.2%} of heat assigned to desorption enthalpies")
