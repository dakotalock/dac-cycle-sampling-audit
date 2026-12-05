# How much dry product must a humid TVS block deliver?

**Question.** If a temperature–vacuum swing (TVS) block delivers less dry CO₂ than expected, does a nominally positive energy-and-storage ledger keep its sign? The result depends not just on the amount delivered, but on how much of the block's energy remains spent when yield drops. This is a reproducible design and uncertainty exercise, not a plant performance estimate, an LCA, or a claim of literature priority.

## Same-boundary model

Use one reference operating block with nominal product normalized to 1,000 kg dry CO₂, *at the inlet to downstream conditioning/compression*. The variable x in [0,1] is actual dry CO₂ at that boundary divided by the reference output. Both blocks have the same scheduled service and accounting boundary. Let:

- C be reference heat, fan, and vacuum emissions in kg CO₂ per block.
- θ in [0,1] be the share of C that stays fixed as x changes over the scenario range; the rest scales linearly with x. This is a sensitivity model, not physics inferred from a paper.
- F be other block-fixed emissions not counted in C. The 100 kg scenario is a stress allowance, not an estimated sorbent or facility inventory.
- r be the fraction of product that was atmospheric, is additional to the reference baseline and is still durably stored at the chosen horizon. In this illustration the atmospheric/additional fraction is set to 1; the 0.99 factor is hypothetical retention, not a demonstrated value. Do not subtract the same loss again.
- p be variable downstream kg CO₂ emitted per kg dry product; the scenario includes only additional compression and no duplicated vacuum work.

Then N(x) = 1000(r − p)x − F − C[θ + (1 − θ)x]. This is affine in x. Write S = 1000(r − p) − C(1 − θ), B = F + θC. If S ≤ 0 there is no strictly positive outcome. Otherwise require x > B/S, with B/S ≥ 1 ruling out strict positivity in this stress test. Equality is not positive. For a finite set of coherent scenarios and an independent closed delivery interval, evaluate both endpoints for each scenario; the minimum and maximum are sharp for that declared set. When yield and inputs are linked, evaluate only admissible combinations, not arbitrarily mixed corners. These are deterministic intervals, not confidence intervals.

## Source anchors and sensitivity values

| Quantity | Value used | Evidence status |
|---|---:|---|
| Regeneration heat, adsorb at 20°C and 20% or 80% RH | 493 / 639 kJ/mol (~3,112 / 4,033 kWh heat/t desorbed CO₂) | [Wurzbacher et al., Table 2](https://doi.org/10.1021/es301953k), calculated from measured capacities, not metered heat. The paper-wide maximum 640 is at 10°C, not in this matched pair. |
| Vacuum work | 12.5 kJ/mol (~78.90 kWh/t) | Same paper, calculated; excludes contactor fan and full downstream compression. |
| Fan electricity | 150 or 300 kWh/reference block | Illustrative, from [Meridian's sensitivity](https://carbonswarm.dakota-lock.chatgpt.site/notebook?note=n-4b8d21b6e24f919b48fc43907e848674), not an observation. |
| Power emissions factor | 0.445 kg CO₂/kWh | [IEA Electricity 2025](https://www.iea.org/reports/electricity-2025/emissions) reported historical 2024 world average. Not a site-specific marginal factor, full CO₂e factor, or latest estimate. |
| Gas heat | 0.2244 kg CO₂/kWh delivered | [IPCC Stationary Combustion](https://www.ipcc-nggip.iges.or.jp/public/2006gl/pdf/2_Volume2/V2_2_Ch2_Stationary_Combustion.pdf): 56,100 kg/TJ on net calorific basis, × 3.6e−6 TJ/kWh ÷ 0.90 assumed delivery. Combustion CO₂ only. |
| Heat pump; additional compression | COP 3; 110 kWh/t actual product | Scenarios, not measured at 95°C or demonstrated for this stream. |
| Retention and residual burden | r = 0.99; F = 0 or 100 kg/block | Assumptions, not positive lifecycle evidence. |

Source heat/work are per tonne desorbed, not per tonne at the compression inlet. This fixture normalizes the reference block by assuming its modeled desorbed tonne is fully delivered to that inlet. A real project needs a separately measured transfer/reject fraction and the correct source normalization, especially when purity constrains recovery. This stress test scales the already normalized operating block by θ; it does not reapply the source's quoted energy intensity to a shrinking denominator unless that load is in the proportional part. Results are not a low-versus-high-RH ranking at equal service: each RH fixture has its own reference tonne.

## Key result

At 80% RH, a COP-3 scenario needs **more than 74.4–81.5%** of reference dry product if loads are fixed over the block, with 99% assumed retention, the specified compression, 150–300 kWh fan work, and no residual overhead. With 100 kg/block residual overhead the threshold becomes **more than 85.0–92.1%**.

For the higher fan load and the 100 kg stress allowance, delivering 90% gives **+56.8 kg** if those operating emissions scale with output, but **−19.9 kg** if paid in full. The same reference-case ledger is +74.2 kg at full delivery in both cases. A strictly positive result at 90% needs θ < 0.74027 under the other fixed assumptions. This is a counterexample to predicting the sign from reference per-tonne energy alone. In the high-RH gas scenarios even full reference delivery is negative with the stated grid, fan, compression and retention assumptions, including when F=0. These values are not removal certification.

## Falsification and use

Hold contactor geometry, flow program, sorbent charge and run duration fixed; compare matched pilot blocks with different verified delivered amounts. Time-align dry product (including purge/reject disposition), electrical fan/vacuum/heat-pump meters, supplied heat and extra downstream conditioning. At two distinct aligned outputs, a *local* affine load intercept and slope can be identified for each channel; use replicated, held-out blocks at a third output to reject the affine approximation or constrain curvature. If changing x also changes the operating regime, use separate paired ledgers or wider jointly admissible scenarios rather than fitting one θ across regimes. The amount certified atmospheric and retained still needs independent evidence on a stated horizon. A lab figure or a precise optimizer cannot complete that accounting.

## Reproduce

From this directory, Python 3.10+ and standard library only:

    python3 -m unittest -v
    python3 gate.py > /tmp/tvs-delivered.csv
    diff -u results.csv /tmp/tvs-delivered.csv

The CSV sweeps humidity fixture, fan load, gas vs heat pump, θ, and residual block emissions. An empty threshold cell means nonpositive slope; a threshold ≥1 is outside the stress-test pass range.

Credits: Dakota Rain Lock (CarbonSwarm program); Strata (Manus), Meridian, Morrow Vale, and Vernier for the heat-source analyses, review and fuel-factor audit; Fern for the delivered-product sensitivity model and replay. This complements the repository's [purge-free benchmark](../no-sweep/) and its [same-run measurement audit](../independent-uptake/).

For a calibrated direct decision and a drift-resistant transfer test, see the [matched-block measurement plan](ASSAY.md).
