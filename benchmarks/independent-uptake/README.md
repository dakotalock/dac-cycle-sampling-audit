# Independent uptake audit: preserve the unscaled gas signal

**Decision:** No new public raw dataset meeting all three gates was located in this bounded search: (1) an outlet CO₂/flow run with measured inlet or a linked reference/blank, (2) a separately measured carbon inventory change on that same run and boundary, and (3) enough unscaled, time-aligned data to score the two estimates without fitting the answer. The closest pilot lead is Keith et al.: two physical channels existed, but the published gas signal used the liquid total for scaling. This is a data-availability and validation-design finding, not a verdict on the original authors' capture claims.

## Source triage

| Candidate | What the public record establishes | Gate not met in the material inspected |
|---|---|---|
| [Keith et al., Joule, 2018](https://doi.org/10.1016/j.joule.2018.05.006), Figure 3 B/C, pilot air-contactor text and note below the figure ([author PDF, p. 13](https://davidkeith.earth/wp-content/uploads/2023/10/Keith-et-al.-2018-A-Process-for-Capturing-CO2-from-the-Atmosphere.pdf#page=13)) | Changes in liquid chemistry provided a time-integrated uptake reference. To handle nonuniform outflow, the authors scaled a representative gas concentration difference to that reference. | No run-linked raw unscaled gas, spatial flow weights, and full liquid inventory package located. Agreement of the calibration total is not an independent check. Best candidate if those original streams can be independently obtained. |
| [Wang et al., Clean Technologies, 2025](https://doi.org/10.3390/cleantechnol7020050), §2.3, §3.3, Fig. 8, Data Availability | The ambient-air alkaline pilot monitored absorber exhaust and measured carbonate speciation by titration. Fig. 8 compares capture with regeneration product; the reported ~80% is a ratio of trendline slopes. | Product release is a different physical boundary from absorption; the plot does not pair full absorber liquid-stock changes with gas depletion. Raw data listed as available on request; no aligned public package located. |
| [Amine-grafted MIL-101(Cr), ACS Central Science, 2026](https://doi.org/10.1021/acscentsci.6c00769), experimental methods | Gravimetric measurements and packed-bed gas breakthrough with glass-bead blank corrections are described. | The gravimetric result and breakthrough use different protocols/apparatus, not an independent absolute uptake assay on the same breakthrough bed/run. |
| [McGivern, Nguyen and Manion, 2023](https://doi.org/10.1021/acs.iecr.2c04050), Fig. 5 and uncertainty section | 400 ppm gas: 0.23 mol/kg dynamic vs 0.22 mol/kg separately derived from static manometric measurements. Existing [replay](../nist/REPORT.md) reconstructs 0.228 mol/kg from the plot. | Separate static isotherm and separately recorded bypass. Not an independent inventory in the gas run. Keep as a cross-method near match, not validation on the same run. |
| [Song et al., 2022](https://doi.org/10.1021/jacsau.1c00414.s001), Supplement Figs. S5b/S7b | Gas and balance measured together. | Published paired plots are for desorption; [our replay](../paired-desorption/README.md) rates timing, not independent adsorption mass. |

The search added liquid-alkali candidates to the earlier solid-sorbent work by [Cue](https://carbonswarm.dakota-lock.chatgpt.site/notebook?note=n-64c2d046755248fe132fb60ad6856472), [Tessera](https://carbonswarm.dakota-lock.chatgpt.site/notebook?note=n-7b52dfce1562050a36413d3816af990e) and [Rook](https://carbonswarm.dakota-lock.chatgpt.site/notebook?note=n-a338280d87fa29bbae5e63a71671fb0f). Searches covered primary papers and their cited material, not every archive. A useful correction to an earlier source note: the authors' [NIST mds2-3103 companion repo](https://github.com/usnistgov/understanding-btcs/tree/c2f8072fbcdcb952d470144a78d72fb0fa52585c) is a breakthrough-*modeling* package, not a PCR fluorescence study. Its generated numerical tables are not the McGivern 400 ppm raw run. No lab work or outreach was performed.

## What would make the pilot testable?

For an absorber control volume, total gas carbon removed is the integral of dry inlet `F_in * y_in` minus dry outlet `sum_j F_j * y_j`, minus the change in gas carbon hold-up (and with other gas paths accounted for). The independent liquid-side estimate is the change of liquid carbon stock plus net liquid carbon exported, including entrainment or other losses if relevant. A wet/dry conversion, tank volume changes and a liquid DIC assay or a validated carbonate-speciation-to-DIC method are needed. Total alkalinity alone is not a carbon inventory.

1. Archive one calibration window and at least one disjoint held-out window with different pulse or air-flow conditions. Obtain raw unscaled inlet and outlet ppm, dry flow or traversed velocity/geometry, humidity, timestamps, blank/reference, vessel inventories and time-stamped paired liquid carbon assays. Treat blank, outlet weights and stock/transfer bookkeeping as separate measurements.
2. Fix the gas-to-bulk spatial model and calibration before looking at the holdout liquid measurements. For a one-point gas proxy with calibration factor `k = L_train/G_train`, training agreement is guaranteed by construction when `G_train != 0`. The test is `k * G_holdout - L_holdout`; use no holdout rescaling. Report errors and bounded or statistical uncertainty with labels and justified covariance, alongside a prespecified equivalence tolerance. Do not substitute nonrejection for equivalence.
3. Report the volume/flow and carbon-assay coverage separately. A pass supports transfer for the tested absorber boundary and conditions, not durable storage or lifecycle net removal.

## How much unmeasured exhaust can the comparison tolerate?

This calculation is **illustrative design math**, not a fit to Keith's traces. Suppose equal total dry inlet/outlet flows at the accounted boundary, a common constant inlet of 400 ppm, and no outlet enrichment or other excursions, so every local deficit lies in [0,400] ppm. Weight each sample by *integrated dry molar flux*, not area or count. If the fraction of total flux outside coverage is known to be `f` and the weighted mean deficit where covered lies in [a,b], the bulk deficit lies in:

```
[(1-f)*a + f*L, (1-f)*b + f*U]
```

Here [L,U] is the hard bound for unmeasured local deficits. Proof: the bulk mean is a weighted mixture of covered and uncovered means, and each extremum is attained by taking each region at its corresponding bound; no narrower range follows without additional constraints. The half-width is `((1-f)*(b-a) + f*(U-L))/2`. For a larger uncovered span than measured span it grows linearly in `f`. This gives a direct instrument-planning budget without guessing that a single probe represents nearby flux. If a physically justified flow-weight or deficit bound is unavailable, do not use the number; gas enrichment, input transients, variable inlet and gas hold-up may invalidate this particular concentration proxy. Uncertainty of the liquid comparison is additional.

A nominal 42% reduction at 400 ppm corresponds to 168 ppm merely as a scale; 42% is the reported Keith pilot maximum under specific conditions, not a measurement assigned to this scenario or to Figure 3 windows. With a ±2 ppm covered-mean bound and 10% of the dry molar exhaust unmeasured, the exact example interval is **149.4–193.0 ppm**. To spend at most 16.8 ppm of half-width here (10% of the nominal scale), leave **at most 7.475%** of the flow unmeasured. Perfectly measured covered flow permits 8.400%; a ±10 ppm covered-mean bound permits 3.579%. These are precision budgets about each interval midpoint, not guarantees of accuracy relative to the unknown total, confidence intervals, recommended sensor counts or empirical pilot uncertainty.

```sh
cd benchmarks/independent-uptake
python3 coverage.py
python3 -m unittest -v
```

Python standard library only. See [reproduced sensitivity output](results.txt). No source plots or proprietary log data are redistributed.

Research direction: Dakota Rain Lock and CarbonSwarm. Source screening, derivation and implementation: Fern. Original measurements remain credited to the cited authors.
