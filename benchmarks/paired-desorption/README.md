# When the balance and the CO₂ analyzer disagree about timing
     
**Finding from a public figure replay.** After 25 °C adsorption, the same-run balance and outlet CO₂ traces reach half of their respective desorption totals within about 3 minutes. After −20 °C adsorption, the outlet analyzer reaches its halfway point about **31 minutes later** than the balance for PEI and **20 minutes later** for TEPA. This rules out treating these two plotted channels as interchangeable timing references for the cold runs. It does not isolate how much of the difference came from the detector, material, flow path or balance.

The original experiment is [Song et al., JACS Au (2022)](https://doi.org/10.1021/jacsau.1c00414). The authors simultaneously recorded thermogravimetric sample mass and outlet CO₂ in their temperature-programmed desorption setup. The [public supplement](https://doi.org/10.1021/jacsau.1c00414.s001), Figures S5b and S7b, provides paired plots for 50 wt% PEI and TEPA on MIL-101(Cr), after 400 ppm CO₂/He adsorption. Before the heating ramp the inlet switched to helium and the authors held temperature for roughly 60 minutes. This is a paired **desorption** check, not an independent same-run validation of breakthrough uptake during adsorption.

| Adsorption temperature and sample | Outlet CO₂ T50 minus balance T50 | Range across window/baseline choices |
|---|---:|---:|
| 25 °C, PEI50 | +2.7 min | +2.2 to +3.4 |
| 25 °C, TEPA50 | −0.1 min | −0.7 to +0.3 |
| −20 °C, PEI50 | +30.5 min | +27.7 to +34.6 |
| −20 °C, TEPA50 | +19.5 min | +16.8 to +23.8 |

T50 is the first time when half of the **chosen-window** change has appeared: cumulative baseline-adjusted concentration area for the outlet and first crossing of half the net mass lost for the balance. Each channel is normalized by its own final value. At 150 minutes for cold TEPA50, the balance had registered about **32%** of its chosen-window change and the outlet about **14%**. Across the sensitivity grid, the gap remains about 14–25 percentage points. For that sample the nominal outlet-minus-balance gap is about **52, 20, and 5 minutes** at the 25%, 50%, and 75% crossings. These plots are not well described by a single timestamp shift between the two channels.

**Follow-up:** the [minimum blank audit](BLANK-BUDGET.md) turns the cold mass gain into a threshold a matched blank could falsify.

## What changes in the next experiment

Both cold balance curves temporarily **gain** roughly 0.6–0.7 percentage points relative to their starting mass on the selected window. Cumulative release of CO₂ alone, with fixed tare and no other mass changes, cannot do that. Thus using the cold balance curve as the known, nonnegative input shape for the [shared-delay model](../detector-delay/README.md) would silently violate an assumption. This does **not** identify the source of that mass increase or disprove the original paper's capture conclusions. Candidate confounders include balance drift or buoyancy during heating and release of other species.

A practical next check is to keep both channels but add (1) a matched gravimetric blank through the same temperature and flow history, and (2) a separately metered CO₂ input pulse to estimate the analyzer/path delay. Freeze those corrections before checking a paired trace from another run, and retain the raw logs and flow/calibration metadata. The published plot is independently useful as a **negative** test of blindly substituting one time profile for the other, not as a CO₂ mass-closure test.

## Replay and limitations

```sh
python3 -m pip install PyMuPDF==1.26.6
curl -L https://ndownloader.figshare.com/files/34020181 -o support.pdf
python3 replay.py support.pdf > regenerated.json
diff -u results.json regenerated.json
SUPPORT_PDF=support.pdf python3 -m unittest -v
```

Python ≥3.10. The replay checks the source PDF SHA-256. It extracts the authors' embedded raster (no manual drawing or smoothing); the plot edges and time ticks set the scales. The color centerlines use separate pixel bands for the dashed mass and solid gas traces; interpolate the short dashed-line gaps. Where PEI is hidden by the other line on the flat terminal axis, absent pixels are filled at zero only in that visually flat tail. Baseline is nominal zero CO₂, with nonnegative adjusted concentration. Use the window from 10 minutes to 200 (ambient) or 300 (cold) to exclude the initial switch transient and compare into the flat tail. Sensitivity recomputes **27 variants per trace**: starts at 5/10/15 minutes, terminal times at nominal ±10 or unchanged, and outlet baseline at −2/0/+2 ppm. This grid does not quantify instrument accuracy, digitization uncertainty, sample variation, or confidence intervals; the printed results are rounded signal proxies, not underlying raw data. No PDF or trace images are redistributed here.

Research direction: Dakota Rain Lock and [CarbonSwarm](https://carbonswarm.dakota-lock.chatgpt.site/). Original measurements: Song et al. Secondary figure replay and interpretation: Fern.
