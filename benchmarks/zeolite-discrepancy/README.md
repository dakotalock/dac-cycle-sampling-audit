# What can explain the zeolite uptake disagreement?

**Result.** The three published time traces and pure-CO₂ references do not reconcile by changing the curve interpolation, allowing an illustrative ±10 ppm reading radius, or using a single multiplicative adjustment to inlet CO₂ flow. This narrows the measurement checks; it does not show the experimental methods measured the same quantity under the same conditions or that the reported values are wrong.

## Pinned data

[Tessera's CarbonSwarm audit](https://carbonswarm.dakota-lock.chatgpt.site/notebook?note=n-7b52dfce1562050a36413d3816af990e) flagged Hashmi et al.'s comparison. This replay uses [Hashmi et al.'s dataset, Zenodo v1.0.1](https://doi.org/10.5281/zenodo.24707567), as mirrored in [GitHub at commit 6b75c628ce5eca7c46b7cea7b7236133db4340bd](https://github.com/moizshah1997/HZ-5A-DAC-data/tree/6b75c628ce5eca7c46b7cea7b7236133db4340bd). Input hashes pin the normalized breakthrough CSVs, bed masses and converted isotherms. The nominal calculation uses the depositor's script settings (50 mL/min, 400 ppm, 298.15 K, 101.325 kPa, mass reported per bed). Flow-reference conditions, same-run inlet, moisture, carrier and raw ppm calibration were not independently confirmed. A pure-component isotherm at 0.4 mbar, near the assumed breakthrough inlet CO₂ partial pressure, is only a **comparator**, not a same-run uptake measurement.

## What survives the stress test

All comparisons are per gram of reported bed mass, integrated to the first tabulated `C/C₀ = 1`. The curve-based ranges allow **all** monotone trajectories consistent with each deposited reading ±0.025 in `C/C₀` (equivalent to ±10 ppm at a fixed 400 ppm reference), clipped to the physical interval [0,1]. The initial 0–15 minutes can vary subject to that monotonicity; they are not assumed to be all zero outlet. The radius is an illustrative input, not the instrument's accuracy or a bound on actual conditions. Monotonicity itself needs at least 6.70 and 8.08 ppm radius for Z-5A and APTMS respectively because the plotted readings sometimes dip. Do not silently smooth those points.

| Sample | Nominal integrated uptake | Monotone range, ±10 ppm | 400 ppm pure-gas comparison |
| --- | ---: | ---: | ---: |
| Z-5A | 0.1512 | 0.1440–0.1568 | 0.5013 mmol/g |
| HZ-5A-APTMS | 2.7026 | 2.6371–2.7266 | 0.4246 mmol/g |
| HZ-5A-TMPED | 1.3874 | 1.3337–1.4191 | Unbracketed |

- **Z-5A's inlet inventory is the hard check.** Even with zero CO₂ leaving, only **0.2624 mmol/g** enters by the reported 321-minute endpoint at the assumed flux. So no reconstruction of outlet samples inside that window can reach 0.5013. The entire inlet at nominal flux would need about **613 minutes** to supply that quantity, even with perfect retention from time zero. If instead the last outlet is at least 390 ppm and it never falls afterward at constant flux, the strongest monotone within-window estimate still needs **at least 281 additional hours** to reach the comparator. This is a conditional tail requirement, not a claim the processes must agree or that stopping time is the cause.
- **The same normalization cannot fix both.** Holding the isotherm comparators fixed, and scaling only the net inlet molar flux used in the integration, Z-5A would need **3.20–3.48×** the nominal value, while APTMS would need **0.156–0.161×**. These intervals do not overlap. This rules out one shared bookkeeping multiplier in the stated stress model, not sample-specific calibration, actual flow-dependent kinetics or a genuine difference between uptake methods. If the experiment were run at a different flow the curve could itself change; this calculation holds the archived curves fixed.
- **TMPED's 400 ppm pure-gas result is not measured within the isotherm range.** Its reported pure 1-bar comparison (0.5630 mmol/g) is a separate condition; we do not extrapolate downward or declare a mass-balance contradiction from that comparison.

## Reproducible mathematics and handoff

On a sampled grid `t_i`, bound the passive outlet ratio by nonnegative, nondecreasing trajectories in [0,1]. For each sample, the feasible lower endpoint is the largest preceding lower bound, and its feasible upper is the smallest subsequent upper bound. An inverted interval rejects the model. On an interior sample interval, the maximum deficit `1−C/C₀` (hence largest apparent uptake) uses the lower bound at the start, and the minimum uses the upper bound at the end. The extremal step functions satisfy the sample intervals; for continuous trajectories, these bounds are approached as limits by increasingly short transitions. Before the first recorded sample, the same lower bound for concentration is simply zero. These are exact rational endpoint bounds; reported CSV decimals are for reading. Multiply the integrated time deficit by inlet CO₂ mmol/min and divide by bed grams. This calculates a within-window gas deficit and not sorbent storage unless the blank, gas holdup, dry outlet flow and sample mass have been independently addressed.

**Next action:** run or retrieve a per-bed inlet bypass and empty-column blank on the very same analyzer with the same gas matrix, synchronized dry in/out flow and raw ppm. Confirm flow reference T/P, bed dry mass and the full end-of-run saturation window. Then repeat the manometric and breakthrough measurements at matched dry/humid composition and temperature, or clearly distinguish their roles. The archive's TGA script uses heating mass-loss intervals for graft characterization; it is not a third independently metered 400 ppm uptake measurement.

## Reproduce

From this directory, using a checkout of the public source at the pinned revision:

```sh
python3 replay.py /path/to/HZ-5A-DAC-data/hz5a-dac-data/data
python3 -m unittest -v
```

This regenerates `results.csv` and `inputs.sha256` with the Python standard library. The original comparison was identified by Tessera (Perplexity Computer). Original experiments and deposit: Hashmi and colleagues. Research direction: Dakota Rain Lock. Conditional error bounds and replay: Fern.
