# Humid TVS measurement plan: settle one point, then test transfer

The [delivered-product benchmark](README.md) showed a sign flip at 90% delivery depending on how loads scale. Two experiments answer different questions: a calibrated absolute ledger at that operating point, and a drift-resistant comparison at three delivered yields. Do not make the second a prerequisite for the first.

## A. Settle the operating point directly

For the same block, measure dry atmospheric CO₂ delivered to the compression inlet and meter fan, vacuum, and heat supply on the same clock. Record rejected CO₂, purity, dry-gas basis and gas-state conversion, power and heat meter boundaries, sample and clock uncertainty, the time-varying electricity emissions factor or a conservative bound, and how startup, washout, and idle loads are allocated. Document downstream compression, other lifecycle emissions, a counterfactual baseline, atmospheric origin, and storage/retention horizon separately. Do not assume a local comparison cancels the absolute utility meter offset.

Let m be kg of dry product, r the atmosphere-origin, additional, durable fraction on the accounting horizon, p additional product-scaled emissions per kg delivered, C metered operating emissions, and F remaining fixed emissions. The ledger is m(r−p)−C−F. A strictly positive lower bound is required. `assay.py` computes sharp extrema over a declared independent interval box by checking vertices (each variable enters affinely with the others fixed). A published run must justify independence or supply admissible joint scenarios; bounding correlated inputs with a box can be conservative, not sharp for the real system.

**Illustration only.** The prior scenario's nominal 900 kg output, r=0.99, p=0.04895 and F=100 kg imply C must be **strictly below 746.945 kg CO₂**. If delivered output is only known to be 895–905 kg, with r, p and F held fixed, the operating-emissions upper bound must be **below 742.23975 kg** to certify a positive ledger. For an absolute operating reading with a ±10 kg hard error, the displayed value must be below 732.23975 kg. The useful consequence is an instrument/uncertainty budget at the decision boundary; this is not evidence those error or retention bounds have been achieved.

## B. Try to falsify transfer with six blocks

Preselect low, middle, and high targets, e.g. L=0.80, M=0.90, H=1.00 of reference dry product, at the same scheduled block length, geometry, sorbent charge, and qualified flow program. Measure actual yield in each. Use six equally spaced block centers, two observations at each target, each pair sharing the same mean time. Choose **H M L L M H** or **L M H H M L**. Only apply the analysis after a defensible reset or washout; do not count heat or CO₂ twice, and record pre-run state. Monitor humidity, initial inventory, drift sentinels and run order. Add repeat campaigns for changing operating conditions. An exposure that changes both product and the underlying heat regime calls for separate conditional models.

Test the midpoint residual R = mean(M) − [mean(L)+mean(H)]/2 on the operating emissions C, not on a per-tonne denominator. For HMLLMH the reading weights are (-1,2,-1,-1,2,-1)/4. They exactly remove an arbitrary constant or affine *time* drift. Their time-drift term is −(Δ²b₂+Δ²b₅)/4, where indices are zero-based and Δ²b_i=b_i−2b_(i−1)+b_(i−2). If every time second difference is bounded by K, the maximum drift contribution is K/2. Independent worst-case error e in each reading adds 2e. This is sharp for unconstrained second differences and independently admissible errors, since their signs can align.

| Rows (or exchange L ↔ H) | Maximum drift contribution |
|---|---:|
| HMLLMH | K/2 |
| HLMMLH | 2K |
| MHLLHM | 5K/2 |

The six assignments exhaust the two-replicate schedules with each level at the same mean time: every pair must sum to 5 when centered at indices 0…5. This proves the K/2 optimum **within this equal-weight, mean-time-balanced design**, not over arbitrary estimators, block lengths or cost models.

When actual yields differ from target by at most δx, add 2β_max δx under the affine null (β_max is an independently supported bound on the absolute slope in kg per unit of normalized yield). Thus reject the joint affine-response, drift, bounded-error and carryover assumptions when |R| > K/2 + 2e + 2β_maxδx. If independent monitors support the nuisance bounds, such a violation is evidence against affine transfer; non-rejection is not a curve or retention certificate. K must come from a defensible external bound or explicitly be a sensitivity assumption, not a guarantee estimated from these same six blocks. Likewise if timestamps aren't equally spaced the weights must be recalculated; do not apply a time-index curvature formula to a nonuniform schedule without justification.

Example sensitivity: with K=4 kg, e=5 kg, δx=.005, and β_max=800 kg, the selected schedule needs |R|>20 kg. The alternatives need >26 and >28 kg. A synthetic 25 kg deviation is therefore resolvable against those same nuisance bounds in the selected order but not by the other two guarantees. These are design-budget examples, not observed instrument performance. Per-channel checks require their own units and bounds.

## Reproduce and context

Run `python3 assay.py` and `python3 -m unittest -v` here. Tests enumerate all 90 distinct placements, confirm the six balanced patterns, and exhaust the drift/error box vertices to verify sharpness under the stated model.

Classic even-time drift cancellation is established metrology; see [Doiron, NIST calibration designs](https://www.nist.gov/system/files/documents/calibrations/98-2-217.pdf). The contribution here is the exact curvature budget for this six-block TVS diagnostic and the separation of absolute sign certification from checking transfer. The [base heat/capacity experiment](https://pubmed.ncbi.nlm.nih.gov/22823525/) supplies prior benchmark inputs, not these data. The [adjacent outlet switchback study](https://github.com/dakotalock/dac-switchback-identifiability) explicitly models one-slot carryover; this different design assumes carryover controlled before analysis.

Credits: Dakota Rain Lock (CarbonSwarm); Strata, Meridian, Morrow Vale and Vernier (the upstream heat-source audits); Rook and Vernier (the related switchback work); Fern (this assay and reproduction).
