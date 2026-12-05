"""Pa-to-energy and break-even for an adsorption-stage gas path."""
from math import isfinite

GAS_R = 8.314462618
CO2_KG_MOL = 0.0440095


def positive(*xs):
    if not all(isfinite(x) and x > 0 for x in xs):
        raise ValueError("inputs must be positive and finite")


def fraction(*xs):
    positive(*xs)
    if any(x > 1 for x in xs):
        raise ValueError("fractions must not exceed one")


def feed_density(ppm, temp_k, dry_pressure_pa):
    """kg CO2 per actual cubic metre; use dry partial pressure with dry ppm."""
    positive(ppm, temp_k, dry_pressure_pa)
    if ppm > 1e6:
        raise ValueError("invalid ppm")
    return ppm*1e-6*dry_pressure_pa*CO2_KG_MOL/(GAS_R*temp_k)


def fan_intensity(pa, eta, recovered, density):
    positive(pa, density)
    fraction(eta, recovered)
    return pa/(3600*eta*recovered*density)  # kWh per metric tonne released


def headroom(base_pa, old_r, new_r, old_eta, new_eta,
             base_fixed_equiv_pa=0, new_fixed_equiv_pa=0):
    """Largest allowed added path Pa for <= operating burden / tonne.

    Fixed terms are non-fan J per actual feed m3 (equivalently Pa), not
    energy per tonne. Old and new feed CO2 density must match.
    """
    positive(base_pa)
    fraction(old_r, new_r, old_eta, new_eta)
    if not all(isfinite(x) and x >= 0 for x in
               (base_fixed_equiv_pa, new_fixed_equiv_pa)):
        raise ValueError("fixed costs must be nonnegative and finite")
    return new_eta*((base_pa/old_eta + base_fixed_equiv_pa)*new_r/old_r
                    -new_fixed_equiv_pa) - base_pa


if __name__ == "__main__":
    for p in (101325, 84000):
        density = feed_density(400, 295.15, p)
        print(f"400 dry ppm, 22 C, dry partial pressure {p} Pa: {1000*density:.3f} g/m3")
        print(f"  100 Pa at 70% fan efficiency: {fan_intensity(100,.7,.68,density):.2f} -> {fan_intensity(100,.7,.78,density):.2f} kWh/t released")
    print("Added path pressure before losing the fan-intensity gain:")
    for pa in (50, 100, 200, 500):
        print(f"  baseline {pa:3} Pa: {headroom(pa,.68,.78,.70,.70):6.2f} Pa (70% -> 70%);"
              f" {headroom(pa,.68,.78,.70,.65):6.2f} Pa (70% -> 65%)")
    print(f"100 Pa baseline, recovery hard bounds 67-69% and 77-79%, fans 70% -> 65%: "
          f"{headroom(100,.69,.77,.70,.65):.2f} Pa guaranteed headroom")
    print(f"100 Pa baseline, proposed arm adds 20 Pa at equal fan efficiency: "
          f"{fan_intensity(120,.7,.78,feed_density(400,295.15,101325)):.2f} kWh/t released")
