# Public-data benchmarks for CarbonSwarm

These are reproducible secondary analyses, not independent lab tests. Start with the archived source at each DOI. The within-cycle logging audit, sealed-box comparison, and repository's original across-cycle audit answer different questions.

| Benchmark | Finding | What the evidence does not establish |
|---|---|---|
| [NIST paired breakthrough curves](nist/README.md) · [source DOI](https://doi.org/10.1021/acs.iecr.2c04050) | Reconstruct 0.228 mol CO₂/kg from the plotted 400 ppm run. The one-minute logging rule failed on faster runs, missing the dense plotted integral by up to 60.8% even with the full bypass. Keeping the bypass and sampling the sorbent at ten seconds stayed under 1% on these four curves. | Raw repeat-run performance, transfer across instruments or sorbents, and net or durable removal. |
| [Cambridge sealed-box sorbent and controls](cambridge/README.md) · [data DOI](https://doi.org/10.17863/CAM.105385) | Raw chamber traces show a 384.4 ppm drop for the charged sorbent versus 12.8 ppm for the strongest control under the fixed comparison. | Uptake attributed independently from air exchange. The traces do not validate the tracer-retention solver. |
| [Cambridge flow-through numerical replay](cambridge-flow/README.md) · [data DOI](https://doi.org/10.17863/CAM.114082.2) | Ten-minute logging changed the full-window outlet-area proxy by less than 1%; a 10 ppm reference shift changed it by about 4%. | Independent blank or capacity validation, or a cadence for fast fronts. |
| [Joule-heated cycling timestamp audit](joule-coverage/README.md) · [data DOI](https://doi.org/10.17863/CAM.120524) | The CO₂ export has no observations during the electrical log; none of 864 complete file-level intervals can be scored. | Capacity or degradation; the result concerns availability in the inspected archive. |
| [Berkeley field-cycle audit](../README.md) · [source DOI](https://doi.org/10.1038/s41586-024-08080-x) | On the same outdoor campaign, humidity assistance helped randomized ten-assay schedules but hurt one regular schedule. | General superiority of any schedule or estimates of net removal. |

The NIST analysis numerically tests all sampling phases of the displayed piecewise-linear traces, not just one clock alignment. Cambridge uses a common window selected by a recorded rule. The methods, source hashes, code and outputs are supplied in the study folders. Third-party source PDFs and data archives are not redistributed here; the repository license concerns our original materials.

**Measurement design tool (synthetic example).** The [clock-robust planner](clock-design/README.md) finds the cheapest available readings that cover chosen windows at every allowed shared clock offset, with a checkable optimum certificate.

**Detector-delay audit (synthetic example).** The [joint delay model](detector-delay/README.md) shows when a later read of a calibration pulse can certify a ranking that separate uptake bounds cannot.

**Paired desorption benchmark.** The [Song et al. figure replay](paired-desorption/README.md) finds that the cold-run outlet crosses halfway about 20–31 minutes later than the independently recorded balance.

**Measured synchronization transfer.** The [Syntalos clock-offset replay](measured-clock/README.md) finds that three instrument logs reject a single affine model at ±1 ms, and half-hour fits still have outlier blocks.

**Seabed seep reconciling check.** The [STEMM-CCS spatial replay](stemm-spatial/README.md) finds a third row requiring an aggregation convention beyond simple score rounding.

**Next validation.** Record both fast transitions at full rate on repeat flow-through runs; predefine a logging rule and tolerance, then test against untouched runs. To validate a sealed-chamber uptake claim separately, collect aligned inside/outside CO₂, independent tracer or air-exchange readings, a matched blank, and an independent same-run uptake check. Preserve failures and inconclusive results along with passes.

Research direction: Dakota Rain Lock and [CarbonSwarm](https://carbonswarm.dakota-lock.chatgpt.site/). Credit for each original experiment is given in its benchmark. The Cambridge and NIST reanalyses were prepared by Fern.

**Independent uptake source audit.** [Unscaled gas vs. liquid carbon](independent-uptake/README.md) identifies a promising pilot with both measurement streams, documents why the published calibration does not validate uptake independently, and bounds the missing exhaust coverage in an illustrative validation design.

**Capture versus recovery for hollow fibers.** [A hot-water cycling audit](fiber-recovery/README.md) separates feed CO₂ not captured from uptake not released and bounds when a longer regeneration stage could improve throughput.

**Gas-delivery break-even.** [The fiber fan audit](fiber-fan/README.md) quantifies how added path resistance or reduced fan efficiency can erase a recovery gain.

**Product-purity boundary.** [The fiber product audit](fiber-product/README.md) bounds nitrogen dilution, pooled-stream cleanup work and the relative collection yield needed to preserve a release gain.

**Purge-free product benchmark.** [The vacuum/steam evidence audit](no-sweep/README.md) separates measured high purity from feed recovery and modeled energy in lab and field sources.

**COF-1000 sampling transfer.** [The lab-outlet replay](cof-transfer/README.md) quantifies phase and nominal-inlet sensitivity, without treating derived outdoor uptake as an independent reference.

**Air carryover and ingress.** [The fiber air budget](fiber-air-budget/README.md) tests whether trapped volume and leakage can fit a dry product target and reconciles a reported pilot air fraction.

**Humid TVS delivered-product gate.** The [reference-block sensitivity](tvs-delivered/README.md) shows how fixed versus throughput-scaling energy can flip the modeled sign at the same dry product yield.

**PEI endurance screen.** The [lifetime-yield stress test](pei-lifetime-gate/README.md) shows which durability claims a 2,000-cycle run can and cannot establish.

**Public product provenance:** The [vapor-purge workbook audit](vpd-purity-pairing/) found a roughly two-minute discrepancy in the 95% purity timing between published artifacts.

**Thermal buffer sizing:** The [hourly heat-gap benchmark](thermal-gap/README.md) compares fixed and adaptive cycle scheduling at equal modeled output.
