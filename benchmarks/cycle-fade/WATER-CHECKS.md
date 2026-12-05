# Three water checks can be enough, but only under a measured drift bound

**Bottom line.** I found published simultaneous gas-phase CO₂ and H₂O measurements for other amine/alumina tests, but not independent mixed-gas water measurements on the 30 cycling samples plotted by Guta et al. The published comparison remains unresolved with respect to that systematic uncertainty. This note asks how many same-run calibration checks would be enough to settle it. It also corrects the prior benchmark's attribution: the cycling study is **Guta, Carneiro and colleagues**, DOI 10.1021/acsami.3c08140.

## What the closest data do and do not show

[Guta et al.](https://doi.org/10.1021/acsami.3c08140) explain that their humid uptake estimate uses a separate humid-N₂ sequence, about 2.2 mg water per cycle; they warn that CO₂ competition may reduce actual water uptake. This calibrates the water-only apparatus condition, not the differential bias while CO₂ is present. [Grossmann et al.](https://doi.org/10.1021/acs.iecr.4c04581) separately monitored CO₂ and water downstream of prehumidified triamine/alumina at 400 ppm. At roughly 40–50% RH, their gravimetric and breakthrough CO₂ estimates were close in Figure 5; their article notes a discrepancy at 20% RH and explicitly cautions that small water changes may evade the RH sensor. This is a hardware and protocol precedent, not a calibration bound for aged PEI/alumina. No measured correction or rate of change is transferred between the studies.

## Exact decision rule for sparse checks

Write `b[i]` for the *signed differential correction* to the observed humid-minus-dry specific uptake at cycle i, in mmol CO₂/g on the reported mass basis. Include dry-arm bias here if it does not cancel. A same-run check at j gives **hard** interval `[l[j],u[j]]`. Assume a justified hard rate bound `|b[i+1]−b[i]| ≤ L`, not just a smooth fit to sparse measurements. Then:

```
lower[i] = max_j (l[j] − L |i−j|)
upper[i] = min_j (u[j] + L |i−j|)
```

The checks are incompatible with the stated rate if any `l[j] > u[k] + L |j−k|`. Otherwise both envelope paths are feasible: each is L-Lipschitz, each stays in the checked intervals, and every compatible path lies between them. Summing the envelopes therefore gives **sharp** bounds on the total correction under this uncertainty set, not merely separate per-cycle errors that might be impossible jointly. Add those sums to the plot-readout interval, keeping the uncertainties separate. A strictly negative upper endpoint certifies a dry lead **in the model**; equality or a sign-spanning interval does not.

The [30-cycle plotted replay](README.md) gives humid-minus-dry **−2.9296 mmol/g** nominally and **[−3.5296, −2.3296]** under the stipulated plot-readout stress. Thus the uncertain total correction must be below **2.3296 mmol/g** to preserve the dry lead. For an illustrative common 25 mg denominator and a pure water-subtraction error, that is about **2.56 mg summed across the 30 adsorption windows**. This is not integrated net water over entire adsorption–desorption cycles: full-cycle cancellation can hide the adsorption-stage error.

## Where and how many?

In the planning scenario of all check intervals centered at zero with common half-width `r`, the upper correction sum is `n r + L Σᵢ dist(i, checks)`. This is a discrete one-dimensional median placement problem. For a block with m equally weighted cycles the best check is at a median and costs `floor(m²/4)` in summed distance. Nearest-check cells are contiguous. Convex marginal costs make a partition into balanced contiguous blocks optimal; choosing a median in each block attains the bound. The script also accepts actual nonzero or unequal intervals, in which case it uses the two envelopes directly rather than assuming zero.

**Illustration only:** if checks give 0 ± 0.02 mmol/g and calibration has justified `L=0.02 mmol/g per cycle`, then:

| Checks | Optimal example cycles | Upper endpoint of corrected humid-minus-dry total |
| ---: | --- | ---: |
| 1 | 15 | +2.7704 mmol/g |
| 2 | 8, 23 | +0.5104 mmol/g |
| 3 | 5, 15, 25 | **−0.2296 mmol/g** |
| 4 | 4, 11, 18, 26 | −0.6096 mmol/g |

So **three are sufficient and two cannot certify** in that scenario. The assumed check precision and drift are not measured capabilities. With 0 ± 0.08 per cycle, even checking all 30 cannot certify the sign under this model. With no established rate bound, unmeasured cycles can hide a correction between checks; collect independent stage-gated water over all cycles, or use validated full-run integrated adsorption-window water balances. Do not estimate a *hard* bound from the same three checks and then use it to claim the interpolation was verified. If dense early commissioning shows abrupt conditioning, bound separately across phases or measure through the change; the balanced placement presumes a uniform rate bound and equal cycle weights.

**Bench steps:** use paired identical starting conditions, compare inert and CO₂-bearing humid streams at the same water chemical potential, and independently meter dry gas CO₂ and adsorption-window water in/out. Close pressure/temperature and gas hold-up on the same windows. Check calibration against a dry/carrier reference and known water delivery, not against water inferred from the same gravimetric mass residual. Establish a justified drift or measure every cycle. Re-evaluate these limits on recovered product and same-basis sorbent mass if the decision is net removal rather than apparent uptake.

## Reproduce

```sh
python3 water_checks.py
python3 -m unittest -v
```

The script regenerates the design CSV and prints the illustrative signs. To check actual bounded observations, run `python3 water_checks.py checks.json` with e.g. `{"drift":"0.02","checks":{"5":["-0.02","0.02"],"15":["-0.02","0.02"],"25":["-0.02","0.02"]}}`. This is an exact-rational benchmark, not a statistical confidence calculation. Exhaustive small cases check the median optimum and joint extremal paths.

Experimental credit: Guta, Carneiro and colleagues; independent gas-analysis precedent: Grossmann and colleagues. Research direction: Dakota Rain Lock. Derivation and replay: Fern. The underlying Lipschitz envelopes and median optimization are classical.
