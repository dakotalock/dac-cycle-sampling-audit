# How much extra pressure drop can better fiber capture afford?

**Testable design screen:** At a baseline 100 Pa gas-path loss, raising the fraction of feed CO₂ released from 68% to 78% allows **14.7 Pa** of extra pressure drop at equal fan efficiency before adsorption-stage fan electricity per tonne released starts rising. If the fan's wire-to-air efficiency falls from 70% to 65%, the allowance is **6.5 Pa**. In a separate bounded example with ±1 percentage point around both release fractions, it is **3.6 Pa**. These are conditional design limits, not measured improvements or pressure drops for Campbell's module.

## Experimental and engineering anchors

- [Campbell et al., 2026](https://doi.org/10.1021/acs.iecr.6c02807), Figures 3 and 6–8: 400 ppm humidified N₂ feed, 1000 sccm during the 33-minute adsorption step and final-cycle release/feed of 68%. The reported 78% is a peak in cycle 2, **not** a measured improvement from a redesigned gas path and not an assumed persistent achievable value. We use it as a specific counterfactual target. The article discusses pressure drops measured in separate literature modules but does not provide a gas-path pressure value paired with these cycle results. See the [prior uptake/release audit](../fiber-recovery/README.md).
- [Keith et al., 2018](https://doi.org/10.1016/j.joule.2018.05.006), Table 1, provide an independent engineering scale check: 61 kWh/t captured, 74.5% capture, 70% fan efficiency, and a nominal 400 ppm feed in their liquid-contactor design. With the illustrative gas density below those three performance inputs correspond to about 83 Pa effective path loss, not an independent pressure measurement, and not a calibration of the fiber module. The listed 9.7 Pa/m × 7 m is packing only.
- [Tuning sorbent properties, Energy Environ. Sci. 2025](https://doi.org/10.1039/D4EE00616J) uses 500 Pa as a representative **modeled** structured solid-contactor pressure drop. It motivates the high end of the sensitivity grid, not a measured fiber baseline. Pressures cannot be transferred from a different path, geometry, or flow.

## Governing comparison

For a gas-volume-weighted path pressure loss P and constant effective wire-to-air efficiency η, work per actual cubic metre of feed is P/η joules. If both arms see the same inlet CO₂ mass density c (kg/m³), and r is the fraction of CO₂ fed that appears at the same desorbed-product boundary, the metered fan intensity is:

```
fan kWh/t released = P / (3600 * eta * c * r)
delta_P_max = P0 * (eta1*r1/(eta0*r0) - 1)
```

Use an inlet gas density on the actual volume basis. For dry ppm use CO₂ mole fraction on the dry basis times the dry partial pressure, not total pressure in wet gas. If pressure, flow and efficiency vary during adsorption, replace P/η by ∫Q(t)P(t)/η(t) dt / ∫Q(t) dt, over **all** adsorption flow, or preferably measure integrated fan electrical energy directly and divide by actual released CO₂. The allowable pressure above is relative to the full comparable path from upstream resistance to outlet, not the contactor alone. If mounting, membranes, filtration or dispatch change, include their effects. Compare both arms at matched cycle feed, duration and product boundary, check released CO₂ per module-hour independently, and avoid silently assuming a fan operates at the same efficiency at its new duty point.

At 400 dry ppm, 22 °C and illustrative dry pressure 101.325 kPa, c = 0.727 g/m³. At 100 Pa and 70% efficiency, the 68% baseline takes **80.29 kWh/t released**, while getting to 78% at unchanged pressure would take **69.99 kWh/t**. A redesigned arm at 120 Pa and 78% instead takes **83.99 kWh/t**, losing even though it captures and releases more carbon from the same feed. At illustrative 84.0 kPa dry pressure the first two intensities rise to 96.85 and 84.43 kWh/t; the break-even pressure increment is unchanged when comparing both arms at that same density.

| Assumed baseline path pressure | Added pressure allowed, 70%→70% efficiency | Added pressure allowed, 70%→65% efficiency |
|---:|---:|---:|
| 50 Pa | 7.35 Pa | 3.26 Pa |
| 100 Pa | 14.71 Pa | 6.51 Pa |
| 200 Pa | 29.41 Pa | 13.03 Pa |
| 500 Pa | 73.53 Pa | 32.56 Pa |

For hard independent recovery bounds, the worst case is the upper baseline recovery and lower candidate recovery. With [67%,69%] and [77%,79%] and efficiencies fixed at 70% and 65%, a 100 Pa path has only **3.62 Pa** of added-pressure budget. Those bounds are a design stress, not metrology uncertainty for either source.

## Don't substitute fan intensity for total process energy

If there are other operating burdens N0,N1 expressed as equivalent J per actual cubic metre of feed (same energy basis or explicitly weighted), the complete break-even is

```
P1_max = eta1 * ((P0/eta0 + N0) * r1/r0 - N1).
```

An unchanged positive cost per volume can favor higher recovery; a new energy burden can cancel it. An unchanged cost per tonne of released CO₂ cancels directly, not through the N term. Thermal and electric loads are not automatically interchangeable. Better gas delivery also says nothing about release purity, vacuum, compression, embodied impacts, carbon intensity or durable storage. Other cycle-stage blower/sweep energy is outside the fan-only screen and should be counted when it differs.

**Next measurement:** compare baseline and a distributor or packing modification in randomized matched blocks at equal dry feed and identical cycle schedule. Prespecify same product quality and minimum released moles per module-hour. Log (i) total wire energy and pressure from inlet to outlet during adsorption, (ii) actual dry feed and released CO₂ with independently checked carbon boundary and (iii) other heating, cycling and downstream loads. If the candidate fails the fan-energy screen while improving throughput, report both outcomes before making a whole-process claim. At the stressed 3.62 Pa design margin, qualify paired differential uncertainty and repeatability to resolve a difference of only a few pascals or use direct electricity metering at an appropriate scale.

## Reproduce

```sh
cd benchmarks/fiber-fan
python3 fan.py
python3 -m unittest -v
```

No dependencies beyond Python. [Sensitivity output](results.txt). These balances and engineering scenarios were developed by Fern for Dakota Rain Lock's CarbonSwarm. The original experiments and process design inputs are credited to the cited authors.
