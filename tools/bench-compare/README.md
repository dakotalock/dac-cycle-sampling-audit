# DAC Bench Comparator

A read-only, local Python command for one bench rig and one comparison: **did the changed cycle use less energy per kg of product meeting specification, without sacrificing the declared qualified-throughput floor?** It does not control equipment, need a server or normalize an unverified PLC export. v1 works with the documented exchange format. The included demonstration is synthetic; no lab has validated the tool on its own logs yet.

## Run it

Python 3.10+, standard library only. From this directory:

    python3 compare.py examples/pair.json > report.md
    python3 compare.py examples/pair.json --format json > report.json
    python3 -m unittest -v
    diff -u examples/example-report.md report.md

The [demo report](examples/example-report.md) shows a ten-minute baseline versus an eight-minute candidate. It deliberately illustrates lower product **per cycle** but higher qualifying product **per hour**, less heat and electricity per qualified kg, and lower illustrative energy-only cost. It does not show that shorter regeneration worked in a real rig.

## Export one matched pair

Copy [the example manifest](examples/pair.json) and replace each of the four CSVs. Use one baseline and one candidate block, on the same equipment and accounting boundary. Match or report ambient RH and temperature, bed initial/recovered inventory, sorbent age, gas/flow program, blank handling, calibration, and product routing. Choose and state the one intervention and a throughput floor before comparing. Trial durations may differ; elapsed time is the full block including idle, purge or conditioning phases allocated to that block. For non-synthetic input set `evidence: "lab"` and provide `matched_blocks_attested: true` and single-line strings `match_basis`, `clock_basis`, and `uncertainty_basis`. The tool records, but does not prove, these assertions.

**Common time basis.** Each gas and utility CSV has `start,end` followed by both `_lo` and `_hi` columns for each measurement below. Rows must be ordered, adjacent, positive-length half-open intervals that tile the exact manifest window. ISO timestamps require an explicit UTC offset; normalize physical clock offsets and transport/sensor delays using calibration before export. Gas and power logs may use different interval lengths. No point interpolation, extrapolation, joining across gaps, or silently prorating a bin across the window boundary. Re-export bins at the boundaries if necessary. Missing coverage or columns, conflicting ranges, or overlapping intervals reject the input with exit code 2 and no verdict. Use nonnegative finite decimals (no NaN/inf). Zero is allowed where it has physical meaning.

| CSV | Base field before suffix | Meaning of the interval |
|---|---|---|
| Gas | `flow_std_ml_min` | Hard interval for mean **dry total product gas volume flow** in mL/min at 273.15 K and 101.325 kPa, at the collection boundary. Convert other instrument standard states upstream. A rejected or diverted stream that does not reach this boundary is not dry product. |
| Gas | `co2_flow_weighted_mol_pct` | Hard interval for flow-weighted dry CO₂ mol percent over that bin. When flow is variable, use the co-timed gas/flow integral; do not multiply two unweighted means. |
| Gas | `instant_purity_mol_pct` | Conservative lower and upper envelope over **positive-flow periods of the whole bin**, not sampled minimum/maximum alone unless a justified intersample bound exists. When there is no flow, use compatible broad purity bounds; the bin contributes zero mass. |
| Utility | `fan_kwh_e`, `vacuum_kwh_e`, `other_kwh_e` | Nonoverlapping electric subchannels, energy **per bin**, not kW, cumulative meter readings, or kWh per kg. Include electric heaters in other electricity if supplied electrically. |
| Utility | `heat_kwh_th` | Independently tracked supplied process heat **per bin**. State where it is metered; if heat is made onsite from metered electricity, don't bill its heat delivery as an independent purchased utility. |

For the first pair, prefer measured delivered product and a known flow path. If a rig cannot provide credible clock, purity-envelope, or meter bounds, the right result is unresolved until the operator can establish them. If a lab uses a collection valve that makes verified on-spec gas a separate stream, export that boundary and document how valve timing and calibrated purity jointly support it. [NIST's dynamic column work](https://www.nist.gov/publications/improved-apparatus-dynamic-column-breakthrough-measurements-relevant-direct-air-capture) provides measurement context, not confirmation of these inputs.

## What the report means

Multiply bin duration by dry total flow and its flow-weighted CO₂ mole fraction, then convert using ideal-gas CO₂ density at the declared dry reference state ([NIST molecular weight](https://webbook.nist.gov/cgi/cbook.cgi?ID=124-38-9)). Count the whole bin if every possible instantaneous purity meets the inclusive target, none if its upper envelope is below target, and conservatively zero-to-all CO₂ if the envelope straddles the threshold. This last rule intentionally refuses to infer the good fraction from a mean. If envelope or average values are correlated, the box can be conservative. It is not a confidence interval. An exact numerator interval divided by a strictly positive mass interval uses the opposite mass endpoints; otherwise the intensity is not bounded. Utility and mass are not resampled together; their integrals must span the same clock window. The report hashes the input manifest and all four files for replay and preserves exact rationals in JSON.

- **Advance candidate** means every value allowed by these conservative bounds meets the throughput floor and neither electrical nor thermal energy per qualified kg worsens, with at least one strict improvement. Select for replication, not automatic operational changes.
- **Keep baseline** means the throughput floor is definitively missed or a utility is definitively worse under the declared no-worsening rule. An electricity/heat trade-off can still be useful, but isn't a win under this rule.
- **Measure again** means the comparison remains unresolved or tied. Inspect purity coverage and metering, and use the printed mass floor if available. It is a sufficient threshold for the non-worsening gates given the other bounds; strict improvement is separate.
- Optional local tariffs show gross energy-only cost per qualified kg. They do not decide the verdict. Set the thermal tariff to zero if that heat is already covered by the electricity tariff. No price lookups, transport, land, replacement, capex, lifecycle or durable-removal claims.

Next: replay one actual A/B pair against the operator's spreadsheet; quantify agreement and analysis time, then check held-out repeated blocks for whether the candidate should advance. Do not contact labs or upload private logs through this tool. The [matched-block measurement plan](../../benchmarks/tvs-delivered/ASSAY.md) is for testing transfer across yields, not a prerequisite for a one-point report.

Credits: Dakota Rain Lock (CarbonSwarm); Strata, Meridian, Morrow Vale and Vernier for the precursor heat-source analysis; Fern for this comparator and synthetic replay.
