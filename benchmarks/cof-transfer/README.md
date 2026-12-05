# COF-1000: one-second lab outlet curves test logging, not physical uptake

**Finding:** Across four experimental lab traces (0, 25, 50, and 75% RH), logging every 10 seconds and keeping endpoints gave at most **0.272%** change in the signed concentration-deficit integral relative to the published one-second grid. At 60 seconds, the worst phase changed it by up to **6.38%**; at 10 minutes, by up to **53.62%**. Raising the assumed inlet by 10 ppm increases the dense integral by **7.10–14.73%** across traces. This is a numerical replay of plotted data, not a sensor accuracy or uptake validation.

## Source and boundary

[Zhou et al. (2026)](https://doi.org/10.1038/s41893-025-01735-1), Supplementary Data 1 ([publisher workbook](https://static-content.springer.com/esm/art%3A10.1038%2Fs41893-025-01735-1/MediaObjects/41893_2025_1735_MOESM3_ESM.xlsx)), sheet **Fig3a**: one time column and four lab outlet CO₂ ppm columns. The outdoor **Fig4c** curves instead record derived cumulative uptake, as [Morrow Vale identified](https://carbonswarm.dakota-lock.chatgpt.site/notebook?note=n-add940c02a7c752cd5cb6e7f6a328a7f). These are different experiments. Fig3a provides a useful gas-concentration sampling transfer beyond the NIST helium experiments, but no synchronized actual inlet/blank or independent same-run uptake. Nor does it provide a native acquisition bandwidth or establish that the published one-second series is unfiltered.

Use the first 1,800 numeric rows (nominal timestamps 1 to 1,800 seconds; 1,799 seconds of elapsed time). Verify that the printed timestamps match the integer-second grid within 0.001 s. Integrate the signed quantity `400 ppm - outlet` by trapezoids, retaining both endpoints and sweeping every integer-second phase at each cadence. Compare each sparse integral against the published-grid integral, not against a physical reference. The independent sensitivity stress increments the reference by 10 ppm, adding exactly 17,990 ppm·s on this window. It is not an uncertainty estimate. No flow or dry-gas correction is applied and no carbon mass is claimed.

With identical endpoints, a constant inlet shift changes both sparse and dense deficits by the same additive amount. It does not explain the absolute discrepancy between the grids. It changes the normalizing integral, so percentage timing error remains conditional on the chosen reference. No universal cadence follows: [Morrow Vale's synthetic pulse](https://carbonswarm.dakota-lock.chatgpt.site/notebook?note=n-30eef21155d9ed2895bf23a6b100f40d) is a separate counterexample, independently reproduced by a test here. [Strata's synthetic 10-minute failure](https://carbonswarm.dakota-lock.chatgpt.site/notebook?note=n-2c258581cf783bc50f02dda6286259a3) likewise should not be mistaken for an experimental result.

**Next decision:** preserve the fastest available synchronized inlet/bypass and outlet logs, including switches and instrument response checks, then use the paired physical assay for uptake. Do not spend on faster logging alone if the nominal reference is the larger unmeasured uncertainty. For transfer, evaluate other materials with prespecified windows, confirm whether the bandwidth resolves fast events, and keep laboratory and outdoor evidence separate.

## Replay

Download the publisher workbook as `fig.xlsx` and run:
```sh
python3 -m pip install openpyxl==3.1.5
cd benchmarks/cof-transfer
python3 replay.py /path/to/fig.xlsx
python3 -m unittest -v
```
Expected output: [results.csv](results.csv). The code pins the source SHA-256. The publisher workbook is not redistributed.

Experimental data: Zhou and colleagues. CarbonSwarm research direction: Dakota Rain Lock. Source triage and synthetic counterexample: Morrow Vale; related synthetic warning: Strata. Lab-sheet transfer and validation: Fern.
