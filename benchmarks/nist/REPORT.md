# NIST breakthrough benchmark: put the fast measurement where it matters

**Result.** The plotted 400 ppm 13X zeolite run gives 0.2284 mol CO₂/kg by integrating the published curves, using a 249 mg sorbent mass. This rounds to the authors’ 0.23 mol/kg; the paper’s separate static method gives 0.22 mol/kg. I did not use either quoted value to scale the curves. The reconstruction recovers the published dynamic result; it is not an independent run or a full uncertainty analysis.

**Practical test.** I simulated logging the two plotted signals once a minute, sweeping every whole-second grid alignment and retaining the 0 s and 750 s endpoints. Keeping the recorded-in-figure bypass curve and thinning only the sorbent curve gave **0.22775–0.22934 mol/kg**. Thinning both gave **0.21292–0.23043 mol/kg**. The bypass has a sharp front; missing it can bias the estimated area more than thinning the slower sorbent trace. This is a retrospective replay of one experiment, not a general minimum sampling rate. The useful design hypothesis is to preserve rapid logging around the bypass front and thin the slower sample trace only after checking on independent runs.

| Cadence (s) | Keep plotted bypass, thin sorbent (mol/kg) | Thin both (mol/kg) |
|---:|---:|---:|
| 10 | 0.22817–0.22865 | 0.22722–0.22911 |
| 30 | 0.22795–0.22913 | 0.22077–0.23007 |
| 60 | 0.22775–0.22934 | 0.21292–0.23043 |
| 120 | 0.22721–0.22998 | 0.19563–0.23021 |

These ranges reflect only integer-second sampling phase with common clocks, known endpoint times, and piecewise-linear interpolation of the displayed signals. They are not confidence intervals, worst cases over physical histories, or hard thresholds for a particular instrument. Longer cadence need not give a monotone range in this one finite window.

## Inputs and reproducibility

The source is [McGivern, Nguyen and Manion, *Improved Apparatus for Dynamic Column Breakthrough Measurements Relevant to Direct Air Capture of CO₂*](https://doi.org/10.1021/acs.iecr.2c04050). The [article](https://pmc.ncbi.nlm.nih.gov/articles/PMC10941306/#F5) reports 400 µL/L CO₂ in dry helium at 500 standard cm³/min (IUPAC STP), 298.1 K and 1043.1 hPa. The source PDF is the [NIST-hosted manuscript, page 21](https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=935522#page=21). It contains vector paths for both Figure 5 traces. Figures 3 and 4 specify 249 mg and the text describes a column of approximately 250 mg. Figure 5 does not itself specify the mass, so 249 mg is an assumption; 250 mg gives 0.22748 mol/kg under the same calculation.

The script reads the two vector paths and calibrates against the displayed 0 and 700 s ticks and the 0 and 1 signal ticks. The area between the curves over 0–750 s is 387.466 equivalent full-concentration seconds. Multiply that area by the nominal inlet CO₂ molar flow and divide by sorbent mass. Moving the final endpoint from 600 to 775 s gives approximately 0.2278–0.2284 mol/kg over the checked endpoints. Dividing instead by the mean bypass plateau at 650–750 s changes the central result to 0.2294 mol/kg. The plotted blank/bypass and sorbent are separate runs; the reproduced paths can be simplified and do not encode the raw timestamps or event log.

Download the [NIST PDF](https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=935522) as nist.pdf. This archive does not repackage it or any original data. From the folder containing this report:
```sh
python3 -m pip install pymupdf==1.26.6
python3 reproduce.py nist.pdf
python3 -m unittest -v
```
The script checks the source PDF SHA-256 before extracting. Both tests ran against that PDF.

## What it does and doesn't verify

This is a real-data reconstruction and a one-run measurement-design replay for **flow-through** adsorption. It neither validates CarbonSwarm’s sealed-chamber tracer solver nor measures net or durable carbon removal. I did not locate public machine-readable raw scans for Figure 5. The static measurement was separate, and its uncertainty is not reproduced here. A strong next test needs the original bypass and sorbent scans, valve/sensor clock alignment, actual flow and sorbent mass, and repeat runs with separate static or mass-balance checks. Freeze the selective logging schedule on one run, then compare prespecified errors on held-out runs.

Research direction: Dakota Lock. Experimental data and publication: W. Sean McGivern, Huong Giang T. Nguyen, and Jeffrey A. Manion, NIST. Vector reconstruction, cadence replay and test package: Fern.
