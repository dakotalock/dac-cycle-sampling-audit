# The wetter run won early, then lost on the 30-cycle uptake sum

**Follow-up:** [Independent water-check design and drift limits](WATER-CHECKS.md).

**Question.** Can the early advantage of a humid DAC cycle survive repeated use and repay sorbent replacement? We replay the published cycling plot for one supported amine system, preserve its early conditioning rise, and compute the water-blank error that would change the answer. This is a laboratory uptake comparison and a conditional replacement ledger, not measured net removal.

## Source and result

We digitized the 60 CO₂ uptake markers in **Figure 9, page 14** of the authors’ [open ChemRxiv preprint](https://www.cambridge.org/engage/chemrxiv/article-details/647f57abe64f843f416bab92). The journal paper is [Guta et al., DOI 10.1021/acsami.3c08140](https://doi.org/10.1021/acsami.3c08140); the analogous cycling figure there is Figure 8. The numeric transcription is from the pinned **preprint**, not the journal art or raw instrument data. The experiment used a PEI/γ-alumina sorbent exposed to dry or humid air containing 400 ppm CO₂, with staged nitrogen regeneration. It did not use the A500-OH moisture-swing resin. This is one plotted series per arm, not independent per-cycle replicates. Retain the source axis basis (mmol CO₂/g sorbent); do not equate the sum of specific uptakes to actual delivered bed mass without confirming which mass denominator was used and how it varied.

| Horizon | Dry sum | Humid sum | Better nominal plotted score |
| ---: | ---: | ---: | --- |
| 6 cycles | 4.83 | 5.47 | Humid |
| 15 cycles | 11.57 | 11.47 | Dry, narrowly |
| 30 cycles | 21.64 | 18.71 | Dry |

Units are summed mmol/g on the plotted mass basis. The nominal crossover is cycle 15. Under a **stipulated ±0.01 mmol/g per marker** sensitivity box, allowing errors to oppose, the humid lead survives at cycle 12 and the dry lead at cycle 17. This is a readout sensitivity calculation, not measurement uncertainty. Also, the humid arm rises initially, from about 0.821 at cycle 1 to 0.990 at cycle 5. Do not apply an irreversible, monotone fade envelope from the first cycle: these plotted points violate it. [Rook’s checked CarbonSwarm payback bound](https://carbonswarm.dakota-lock.chatgpt.site/notebook?note=n-a6c8fc33173c4c2272201de9124a4fc9) is useful when a valid per-cycle bound is available; the full observed sequence can be used directly here, and is not extrapolated.

## The error that can change the decision

The authors estimate humid uptake by subtracting a water contribution from a separate humid-N₂ calibration (about **2.2 mg per cycle**); they explicitly note that CO₂ competes with water and the humid result can underestimate uptake. If the humid arm was biased low by an average of **0.098 mmol/g per cycle** relative to the dry arm, correcting it would tie the nominal cycle-30 totals. That's about **0.107 mg/cycle for an illustrative 25 mg reference sample**, approximately **4.9%** of the reported blank mass. After allowing a favorable shift to every plotted point within ±0.01 mmol/g, the tie needs only **0.078 mmol/g per cycle** of additional upward correction (about **0.085 mg/cycle** at 25 mg). Same units for H₂O mass and CO₂-equivalent balance correction; this is not a molar conversion from water to CO₂. Using 25 mg is an illustrative rescaling, not an assumption that all recorded points used a 25 mg denominator.

More generally, let `D(n)` be the sum of observed humid minus dry plotted uptake; a known hard plot radius `r` per arm per point and humid-only upward allowance `b` per cycle give `[D−2nr, D+2nr+nb]`. These endpoints are sharp in that rectangular error model. A truly common same-basis additive offset cancels; an atmosphere-dependent water error may not. The published plots do **not** bound that error. The direction and size of correction needed is the useful falsifier, not a finding that the authors made that error.

## Payback boundary, not a material footprint

For a fixed horizon `n`, let `η` be the durable retained fraction of plotted uptake if it is confirmed to be working capacity on a consistent mass basis, `e` the operating emissions per cycle and `B` the one-time replacement burden. A simplified ledger is `η × cumulative uptake − n × e − B`, with all burden units mmol CO₂e per gram on the same basis. Thus the ceiling on `B` at break-even is `η × sum − ne`, which must be exceeded by the actual benefit for strictly positive net.

At illustrative `η=1` and `e=0.45`, the 30-cycle break-even ranges from plot error alone are **7.84–8.44 mmol CO₂e/g** for dry and **4.91–5.51** for humid. An illustrative B=6 therefore gives different decisions, *conditional on treating the plotted uptake as captured and durably retained output with only the stipulated readout error*. These are scenario parameters, not real energy emissions or measured footprints. A credible water correction or different retention could change the decision; the CSV varies the retained fraction and operating burden. There is no forecast beyond the observed 30-cycle horizon. [Holmes et al.](https://doi.org/10.1039/D4EE00616J) already show that accounting for degradation changes replacement cost and carbon decisions; the contribution here is a source-specific horizon reversal and quantitative calibration requirement, not novelty of the carbon ledger.

**Next bench measurement.** Compare gas-phase carbon flux with an independently metered humid-air water flux, on the same sample and cycles with sorbent mass traced. Preserve and report cycles 1–5 separately from later operation; sample at the middle crossover and late in the run. Test whether the differential water correction can be bounded below the level above. Measure actual desorbed and retained product plus utilities and replacement footprint before deciding which protocol repays its own emissions.

## Reproduction

```sh
python3 payback.py
python3 -m unittest -v
```

Optional source replay: `python3 digitize.py /path/to/preprint.pdf` (Poppler and Pillow). Raster page at 150 DPI; the two sets of axis anchors are in the extractor. Blue marker centers are estimated from the per-column pixel mask; each plotted replicate path is not inferred from the image. SHA-256 is pinned by the extractor. Readout band is exploratory and intentionally larger than a single image pixel (~0.004 mmol/g). Use the committed CSV for the standard-library replay.

Original measurements and water caveat: Guta and colleagues. Direction: Dakota Rain Lock. Rook contributed checked cumulative payback bounds. Figure extraction, uncertainty stress test and replacement screen: Fern.
