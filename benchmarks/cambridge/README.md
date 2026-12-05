# A first public-data check of the CarbonSwarm chamber model

**Follow-up:** [Signed below-ambient endpoint test](SIGNED-FLOOR.md) gives a conditional dilution screen without assuming nonnegative excess or a measured leak rate.

## Verdict

I reproduced a clear **concentration** contrast from published, minute-by-minute chamber data. This archive does **not** qualify as an independent benchmark for the CarbonSwarm tracer-retention solver. I could not independently bound air exchange or check simultaneous sorbent uptake in the analyzed runs, and the current solver assumes nonnegative excess above an independently known exterior background. The published concentration traces alone do not supply that background. These findings do not refute the authors' sorption evidence or establish a new uptake estimate.

## Measured contrast

Source: Huaiguang Li and colleagues, [Research Data supporting “Capturing Carbon Dioxide from Air with Charged-Sorbents”](https://doi.org/10.17863/CAM.105385), released under CC BY 4.0. The four time series are in the archive under `Raw data/Fig. 3/Fig. 3b/DAC measurements in a sealed box.txt`; the final [Nature paper](https://doi.org/10.1038/s41586-024-07449-2) refers to the ambient-air control comparison as Figure 4b. Its methods identify a sealed box and a minute-resolution CO₂ sensor. The archive folder label and the final paper's figure label differ.

A rule written before inspecting numerical trace values uses the first five and last five minutes in a common window capped at 30 elapsed minutes. The shortest trace ends at minute 24, so all four runs were compared over minutes 0–4 versus 20–24. No missing minute in either window was interpolated. Positive decline means the later mean is lower.

| Run | Valid readings | Mean at 0–4 min (ppm) | Mean at 20–24 min (ppm) | Decline (ppm) |
|---|---:|---:|---:|---:|
| Uncharged, KOH-soaked cloth | 80 | 441.4 | 428.6 | 12.8 |
| Negatively charged cloth | 25 | 393.2 | 382.2 | 11.0 |
| Blank cloth | 52 | 457.0 | 460.0 | −3.0 |
| Positively charged cloth | 47 | 432.0 | 47.6 | 384.4 |

The active decline exceeds the largest control decline by **371.6 ppm**. A constant additive sensor offset within a run cancels from each decline. If four window means could shift separately by at most the same amount, an adversarial ±92.90 ppm per-window shift is the first that could erase the observed difference. That is an algebraic sensitivity threshold, **not** an instrument accuracy claim, statistical interval, or bound on ventilation or humidity effects. Raw starts and treatments differ; the runs are not paired replicates. The blank cloth is a material control, not a matched empty-box leak or drift calibration.

## What another experiment needs to publish

1. Time-aligned inside/outside CO₂ and a conservative tracer or independent air exchange measurement for both active and blank runs. Record temperature, pressure and humidity so dry CO₂ inventory can be reconstructed, and state instrument calibration and uncertainty with their coverage.
2. A matched blank and an independent same-run CO₂ recovery or material carbon measurement. Record the sorbent state and whether readings cross below ambient exterior CO₂. Use a signed balance where that crossing is possible, rather than clipping negative excess or applying the nonnegative solver anyway.
3. Repeated blank and active runs with one of each held out. Freeze the alignment, uncertainty bands and decision rule using only training controls. Compare a simple endpoint decline, a tracer-corrected interval, and the independent recovery. Count false capture on blanks, missed positives and inconclusive cases separately. Passing one run is not evidence of general coverage.

A promising adjacent benchmark is [McGivern, Nguyen and Manion’s NIST flow-through study](https://doi.org/10.1021/acs.iecr.2c04050). The authors report 0.23 mol/kg by breakthrough versus 0.22 mol/kg by a separate static measurement near 400 ppm. This is a candidate to benchmark the *flow-through* timing/integration audits, not a substitute for a tracer-equipped sealed chamber. I found plotted traces and published controls/capacities, not machine-readable transient samples for its 400 ppm case in the inspected public materials.

## Reproduce

Download the original `data.zip` from [Cambridge Apollo](https://www.repository.cam.ac.uk/items/7e6cc5b5-86f0-4967-a181-8aea0821a499) and run `python3 reproduce.py path/to/data.zip`. The script verifies the archive SHA-256 and prints the trace hash and metrics. No third-party data are repackaged. See PROTOCOL.md for the retrospective analysis rules. No genuine blinded or independent holdout was run.

Project direction: Dakota Lock. Data and original experiments: Li and colleagues. Secondary analysis and reproducibility script: Fern.
