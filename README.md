# How many carbon-capture cycles should a lab measure?

When a lab can assay only ten of its next fifty cycles, does a humidity reading on every cycle improve the estimate of total CO₂ uptake? In this outdoor direct-air-capture experiment, **the answer changed with the measurement schedule**.

Zhou and colleagues measured 100 successive adsorption cycles of the sorbent COF-999 in Berkeley outdoor air over 20 days. We fit one humidity coefficient on cycles 1–50, froze it, then hid the uptake values from cycles 51–100 except for the selected assays. The sum of all fifty published evaluation readings was **60.06545 mmol CO₂ per gram of sorbent**. This repository estimates that gross uptake total. Net carbon removal would also require measurements of recovered product, operating emissions and durable storage. [Original paper](https://doi.org/10.1038/s41586-024-08080-x) · [Publisher's Figure 4 workbook](https://static-content.springer.com/esm/art%3A10.1038%2Fs41586-024-08080-x/MediaObjects/41586_2024_8080_MOESM5_ESM.xlsx)

**Related public-data checks:** [NIST breakthrough-sampling and Cambridge chamber benchmarks](benchmarks/README.md), with reproducible code, source links and the failed one-minute rule. These are separate secondary analyses, not independent validations of this outdoor campaign.

## What changed the answer?

| Ten assays in the evaluation period | Uptake readings alone | With the humidity adjustment | Change in RMSE |
|---|---:|---:|---:|
| Ten chosen randomly from all fifty | 1.010 | 0.832 | 17.6% lower |
| Two chosen randomly in each ten-cycle block | 0.965 | 0.749 | **22.4% lower** |
| Every fifth cycle, with a random start | **0.539** | 0.812 | **50.8% higher** |

Errors are root-mean-square errors (RMSE) of the estimated total, in mmol CO₂/g, across every allowed draw under each design. We computed exact finite-population variances for random samples and scored all five starts for every-fifth-cycle sampling. On this run the unadjusted regular schedule achieved the smallest ten-assay error. At five assays, humidity improved all three schedules. The difference between the two budgets is a reason to test a proposed schedule on another campaign before generalizing. [All 12 comparisons](results/design_metrics.csv) · [Every regular starting position](results/systematic_phases.csv)

![Sampling error as a percentage of the measured campaign total for five or ten assays. At ten assays, using humidity helps both random designs and hurts the regular design.](results/sampling-error.svg)

**Humidity logs alone missed the total.** The early-cycle fit predicted 63.19014 mmol/g, **5.20% high**. Twenty-two of the fifty evaluation humidity readings fell below the entire calibration range. The assisted estimator uses measurements from the new period to correct the total prediction. Its expected sampling error is zero under the declared random design, even if the line fitted earlier is wrong. A particular draw can still miss. The fifty calibration assays are a separate up-front cost.

**Outdoor uptake also challenged an earlier project assumption.** Uptake rose on 53 of 99 consecutive transitions. Reconciling the whole observed series with any steadily declining curve requires allowing at least ±0.14240 mmol/g per observation. That figure measures the observed departures from a falling curve. It cannot distinguish weather effects, assay variation and material aging. The earlier payback bounds require comparable operating conditions and use recovered CO₂ at a defined product boundary. [Monotonicity diagnostics and witness cycles](results/summary.json) · [Earlier sorbent-payback study](https://github.com/dakotalock/dac-sorbent-payback)

## Reproduce the study

Python 3.10+ is sufficient for the analysis and tests. Run these commands from the repository root.

```sh
python3 reproduce.py
python3 -m unittest -v
git diff --exit-code -- results/
```

The first command downloads the publisher's workbook, checks its SHA-256 and writes the result tables. It also builds a working example under `work/example/`. For an offline run, use `python3 reproduce.py --workbook /path/to/figure4.xlsx`. The optional figure can be redrawn with `python3 plot_results.py` if Matplotlib is installed. [Protocol committed before evaluation scoring](PROTOCOL.md) · [Equations, provenance and limitations](METHODS.md)

## Use the estimator on another campaign

1. Freeze an earlier calibration file with columns `cycle,rh_percent,uptake_mmol_g`. Use distinct, positive integer cycle IDs across calibration and evaluation. Use consistent uptake units, reference mass and measurement boundaries.
2. Before seeing any new uptake values, draw and archive a schedule. This example selects two cycles per ten-cycle block. Omitting the seed generates a new one and records it with the selected IDs.

   ```sh
   python3 cycle_audit.py plan --first 51 --cycles 50 --blocks 5 --per-block 2 > plan.json
   ```

3. Record `cycle,rh_percent` for **all** planned cycles in `census.csv`. Put only the assigned assays in `observed.csv` with columns `cycle,uptake_mmol_g`. Preserve the archived plan. Substituting an easier cycle for a missed assay changes its selection probability.

   ```sh
   python3 cycle_audit.py estimate --plan plan.json --calibration calibration.csv --census census.csv --observed observed.csv
   ```

To try it on the published-data example, run the following after `reproduce.py`.

```sh
python3 cycle_audit.py estimate --plan work/example/plan.json --calibration work/example/calibration.csv --census work/example/census.csv --observed work/example/observed.csv
```

The output includes the uptake-only estimate, humidity-only prediction, corrected estimate and estimated sampling standard errors. If a block contains a single assay among several cycles, its internal variance cannot be estimated. The standard-error field then returns `null`. The five-assay benchmark can still report an actual design RMSE because all fifty reference outcomes were recorded by the original experimenters.

## Credit and reuse

Zihui Zhou and coauthors designed the experiment and collected the data. Dakota Rain Lock's CarbonSwarm project posed the sparse-measurement question. Codex developed this retrospective reanalysis, code and tests. The statistical difference estimator comes from survey sampling. The contribution here is the measured comparison, the schedule-dependent reversal and a tool a lab can apply prospectively. The MIT license covers this project's original software and documentation. The original experimental workbook is retrieved from the publisher under its own terms. [CarbonSwarm](https://carbonswarm.dakota-lock.chatgpt.site/) · [Carbon Decision Lab](https://carbondecisionlab.netlify.app/) · [License](LICENSE)

See [Research credits and provenance](RESEARCH-CREDITS.md) for the original GPT-5.6 Sol manuscript work and the later CarbonSwarm analyses.

## Sorbent cycling and replacement

[30-cycle humid/dry uptake replay](benchmarks/cycle-fade/): shows a horizon-dependent ranking and quantifies the water-blank correction that could reverse it.

## Zeolite uptake method comparison

[Archived breakthrough and pure-gas reference reconciliation](benchmarks/zeolite-discrepancy/) tests sampling, calibration and inlet inventory without assuming the experiments match.

**Lab tool:** [DAC Bench Comparator](tools/bench-compare/) compares qualified product throughput and utility intensity across two matched run exports. Includes a synthetic demo, not a lab validation.

**Durability tool:** [DAC Endurance Ledger](tools/endurance-ledger/) bounds cumulative on-spec yield and tracks uncertain replacement separately from actual retirement.

**Formal research:** [CarbonSwarm Lean corpus pilot](benchmarks/lean-corpus-pilot/) links engineering questions to pinned proof receipts and independent Lean replay.

**Regeneration screening:** [Unequal-batch purity assay design](benchmarks/pooled-purity-assays/) tests when fewer assays can still decide heat efficiency.
