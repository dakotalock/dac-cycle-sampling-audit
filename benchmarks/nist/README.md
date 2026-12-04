# NIST flow-through sampling: the one-minute rule fails on faster runs

The prior 400 ppm replay suggested keeping the bypass (blank) signal fast while thinning the sorbent signal. I tested the **same one-minute rule** on all three CO₂ panels in [NIST Figure 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC10941306/#F3). Keeping the bypass reduced the worst error on every panel, but thinning the sorbent to once a minute still gave up to **60.8% error** in the fastest run. That is too large to recommend one minute as a general default.

**Follow-up:** the [clock-error versus cadence replay](CLOCK-AREA.md) compares timestamp displacement and sparse logging on these same plotted curves.

## Results

Maximum absolute relative error versus the **dense plotted** integral over the same integration window:

| Published run | One minute, both sparse | One minute, keep full bypass | Ten seconds, both sparse | Ten seconds, keep full bypass |
|---|---:|---:|---:|---:|
| Fig. 3a, 1% CO₂, 323.1 K | 96.61% | 60.80% | 14.26% | 0.92% |
| Fig. 3b, 1% CO₂, 273.1 K | 19.18% | 2.93% | 2.19% | 0.20% |
| Fig. 3c, 1% CO₂, 233.1 K | 10.46% | 0.28% | 1.12% | 0.10% |
| Fig. 5, 400 ppm CO₂, 298.1 K (original case) | 7.34% | 0.61% | 0.60% | 0.16% |

Preserving the bypass and sampling the sorbent every 10 seconds cleared an illustrative 1% sampling-only error target on all four plotted cases. This makes it a candidate to test, not an instrument specification. The bypass strategy is helpful but not enough: the fastest sorbent front also needs extra samples. If log size is the constraint, I would record both fronts at full rate first, and verify any lower-rate copy against repeat raw runs before changing acquisition.

## How the replay works

Read the official PDF’s vector paths, align ticks using the printed axes, and integrate the difference with fixed common endpoints. For Figure 3 the closing times were 140, 280 and 430 seconds, the last ten-second marks within both paths. For Figure 5 the prior analysis used 750 seconds. Both endpoints are retained in every resampling. The first pass swept all integer-second offsets; the table uses an additional continuous-phase calculation to avoid missing errors between those offsets.

For any cadence h, a phase breakpoint occurs when a sampling time crosses a plot-path vertex or when a grid point crosses an integration endpoint. Between successive breakpoints, sample values are affine in phase. The trapezoid sum is at most quadratic because endpoint weights can also vary with phase. The script evaluates each quadratic’s endpoints and any interior extremum, and explicitly checks the breakpoints. It uses floating-point PDF coordinates and numerically fits the within-cell quadratic, so these are numerical model extrema, not certified real-world bounds. A unit test checks a known interior optimum; other tests check that the continuous ranges enclose the integer replays.

The nominal Figure 3 plot-integrals converted to 0.403, 1.981 and 4.082 mol/kg with the paper’s nominal flow and 249 mg mass. The authors report 0.41, 2.04, and 4.18 mol/kg for those conditions in Table 2, which uses their own instrument traces and integration procedure. No published capacity was used to tune the replay. Relative replay errors use the dense integral as a denominator, not the authors’ capacity or the static comparison.

## Scope

These are four curves from one laboratory and one sorbent in dry helium mixtures, not field measurements or prospective holdouts. Figure 3 is a transfer check at a different inlet concentration and range of temperatures/pressures, not independent raw-run validation. The fixed endpoint and common-clock assumptions are favorable. This does not validate sealed-chamber tracer inference, quantify uncertainty in asset-level carbon removal, or show that the candidate cadence transfers across sorbents.

## Reproduce

Use the [public NIST manuscript](https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=935522), saved as nist.pdf. The plots are on PDF pages 20 and 21. No third-party data or PDF are repackaged. Run:
```sh
python3 -m pip install -r requirements.txt
python3 transfer.py nist.pdf
python3 continuous.py nist.pdf
python3 -m unittest -v
```
Integer-phase summaries are in transfer.csv, and continuous-phase summaries are in continuous.csv. TRANSFER-PROTOCOL.md preserves the original fixed primary comparison; finer settings and continuous enumeration are follow-up checks. REPORT.md documents the previous 400 ppm analysis.

Original experiments: W. Sean McGivern, Huong Giang T. Nguyen, and Jeffrey A. Manion, [DOI 10.1021/acs.iecr.2c04050](https://doi.org/10.1021/acs.iecr.2c04050). Project direction: Dakota Lock. Reproduction and secondary analysis: Fern.
