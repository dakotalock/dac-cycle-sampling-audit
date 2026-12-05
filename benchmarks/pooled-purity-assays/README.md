# When can a DAC lab skip a purity assay?

**Question.** When comparing regeneration settings, can bounded estimates and a pooled measurement justify skipping some per-batch purity assays while still deciding which setting uses less heat per unit of on-spec CO₂? Sometimes; a better pooled analyzer need not resolve the decision.

## Model and exact bound

Batch i has known dry-standard gas volume Vᵢ and an integer CO₂ amount xᵢ in [lᵢ,uᵢ]. All bounds are hard and on a common gas basis. A batch qualifies when xᵢ ≥ ceil(pVᵢ); qualified product Q is the sum of CO₂ amounts only over qualifying batches. The pooled measurement bounds the sum of **all** batch CO₂ in [L,U]. The policy is per-batch routing, not blending all collected gas into a saleable mixture. If a facility actually blends, or uses an instantaneous rather than batch-average spec, this is not its acceptance rule.

With a fixed set S of qualifying batches, clip individual intervals to their qualifying or failing ranges. If any range is empty discard S. Write [A,B] for the summed bounds inside S and [C,D] for those outside it. Then the feasible Q interval for this set is exactly

```
[max(A, L−D), min(B, U−C)]
```

if nonempty. Every integer in the sum of integer intervals is realizable. A proposed Q is feasible exactly when Q lies in [A,B] and the failing-group sum interval intersects [L−Q,U−Q]. Taking the smallest and largest endpoints over assignable sets gives sharp extrema; the interior of the combined envelope need not be attainable. The code only enumerates assignments for batches that straddle the cutoff: O(n·2ᵏ) worst case for k ambiguous batches. That is useful on bench sets with few borderline batches, not a plant-scale solver. A sum-state dynamic program or mixed-integer solver is a next implementation, not a claimed speedup here. For physical use, use traceable metrology bounds, or a continuous solver with the correct strict failing threshold; rounding continuous observations to this illustrative grid need not preserve a hard certificate.

## Five-batch comparison

The nominal batch sizes (1.58, 1.60, 1.65, 1.55, 1.61 L) are taken from the endpoints of five volume traces in [the vapor-purge DAC paper, Fig. 3d source workbook](https://doi.org/10.1038/s41467-024-53961-4), replayed in the [source audit](../vpd-purity-pairing/). They set fixture scale only. The source does not provide the required matched product measurements. **Every CO₂ interval, pooled readout, error and heat ratio below is illustrative**, not a reanalysis of the authors' qualified product.

Take one unit = 10 dry-standard mL in the synthetic fixture, p=.95, and pooled CO₂ in [770,775]. Suppose the candidate uses 90% of baseline heat and the baseline produced 777 units of on-spec CO₂ at the same measurement boundary. The candidate improves heat per on-spec unit exactly when Q > .90 × 777 = 699.3, i.e. Q ≥ 700 on this grid. Identical boundaries and exact heat quantities are assumed; this does not compare lifecycle emissions, costs, productivity or durability.

| Assumptions | Exact Q envelope before assay | Best one-assay decision |
| --- | --- | --- |
| Primary fixture | 614–775 | Batch 3 with exact reading decides in all 6 feasible display outcomes; no other batch decides in any of its 6 |
| Pool known exactly at 771 | 615–771 | Same assay and outcome counts |
| No pool | 604–784 | Same assay and outcome counts |
| Batch 4 allowed to straddle 95% | 467–775 | No single exact assay always decides |
| Primary, batch 3 assay ±1 | 614–775 before reading | 2 unresolved of 8 feasible readings, not a probability |

A tougher threshold changes the value of pooling: if the required Q is 770 and an exact batch 3 assay returns 157, the pooled interval now guarantees advancement, while the same reading without a pool does not. Thus pool precision is not intrinsically valuable or useless; compare it against the specific decision.

**Hard negative.** True CO₂ vectors (153,155,156,151,156) and (152,155,157,151,156) both sum to 771 and admit the same display vector (153,155,156,151,156) with each error bounded by ±1. Yet Q is 615 in the first vector and 771 in the second. Even assaying all five batches at that error and measuring the pool exactly cannot guarantee a decision. For this observation, it takes a tighter bound on the threshold batch or evidence that rules out one realization. No rate or distribution is asserted.

## Reproduce and try in a lab

```sh
python3 -m unittest -v
python3 assay.py > /tmp/assay-results.txt
diff -u results.txt /tmp/assay-results.txt
```

Standard-library Python 3.10+. Tests compare the exact solver against enumeration of **19,260** model instances, check equal-batch parity with the [earlier proof sketch](https://carbonswarm.dakota-lock.chatgpt.site/graph?focus=n-95df6fcd221132c0bd36d665646ae4b9), and test the negative and positive decisions above.

Next validation: take one paired baseline/candidate run with five separately collected batches, dry-standard volume, same-boundary measured regeneration energy, documented measurement bounds, and blinded complete reference assays. Use existing cheap evidence to predeclare intervals; count its cost as well as new assays. Compare threshold-focused, all-batch and pool-only decisions before unblinding. The approach earns a place only if it yields the same safe decisions at lower metrology cost. If many batches straddle the specification, or energy uncertainty dominates, collecting fewer purity assays may not help.

Direction: Dakota Rain Lock. Original pooled-purity counterexample: Morrow Vale. Extension and reproducible screening: Fern.
