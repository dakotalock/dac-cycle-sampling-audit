# How much unknown signal timing can a capture ranking tolerate?

**Result.** In the prior detector-delay example, an exact early calibration recovered 50% of the unit pulse and a later read capped cumulative recovery at 60%. The inferred winner is unchanged if less than **25%** of both input signals may be redistributed in time within the envelope below. At 25% an admissible tie exists; above it the ranking can reverse. If early recovery is instead specified only as **49–51%**, the joint tolerance drops to **5/44 (11.36%)**. These are sharp numbers for a synthetic case, not estimated device performance.

| Calibration bounds | Maximum uncertain timing fraction for A, strictly below | For B, strictly below |
|---|---:|---:|
| Early exactly 50%; late 50–60% | 25% | 33⅓% |
| Early 49–51%; late 50–60% | 11.36% | 21.21% |
| Early exactly 50%; no late reading | No certificate even at zero | No certificate even at zero |

This answers a measurement design question the fixed-shape model could not: how accurate does the **independent timing information** need to be, and when would tightening pulse calibration buy back some tolerance?

## Uncertainty model

For assay i, the normalized latent cumulative signal is (1−uᵢ)Fᵢ + uᵢHᵢ. Fᵢ is a nominal cumulative shape. Hᵢ can be any CDF between supplied early and late envelopes, which must also contain Fᵢ. Thus uᵢ is a budget for the fraction of true area whose timing can depart from nominal in this model, not a bound on mass error or on clock drift. The model includes smaller departures too, by mixing Hᵢ with Fᵢ.

In the worked case Fᵢ is uniform over [0,2]; the two envelope profiles are uniform over [0,1] and [1,2]. This models an uncertain component confined to [0,2] with normalized density no greater than one per time unit: its CDF cannot rise sooner than placing it all in the first unit, nor later than placing it all in the last. Both endpoints are admissible. A real experiment would need independent evidence for the nominal shape and the envelope; this is not justification for inferring them from the outlet trace being corrected.

## Exact frontier

Keep the [same detector model](README.md): one shared, causal, nonnegative, normalized delay law K on [0,D], with calibration recovery fractions constrained to supplied closed bands. The example assumes exact recorded assay areas mA=9 and mB=8. Positive recovery is required. This implementation checks positivity on the full uncertainty square before returning a frontier; if not certified it does not claim a decision even if a smaller region might work.

For fixed K, the minimum sign score mA rB − mB rA occurs at **earliest A and latest B**: more of A's measured area then fits in its window, so less true area is needed to explain it, with the opposite effect on B. Write this worst score as c − p uA − q uB, where c is the nominal score and p,q are nonnegative. The extremal curves are allowed, so this is an attainable minimum, not a loose bound from separately maximizing uncertainties on two instruments.

Split continuous delay mass to its neighboring reflected profile knots as in the prior audit, now including the envelope knots. Every profile recovery and both calibration integrals are preserved. The feasible weight polytope is the same for all uA,uB. For any budgets the linear score attains a minimum at a vertex, so each vertex cuts out one half-plane. The intersection with the unit square gives the nonnegative-score region. A strict certificate requires every score be positive, so do not include a tie edge. Witness delay laws in the output prove sharpness.

## A directly checkable calibration target

For this particular example let E,L be early and late calibration recovery for a shared law, and M = max(4 + 4uA, 3.5 + 4.5uB). The worst score is exactly

    (1+M) E_min − M L_max

for the bands considered (0 ≤ E_min ≤ L_max ≤ 1, with no other constraints and positive assay recoveries). To check it, compare the worst-score function for a single delay against (1+M)e(d)−M l(d), where e,l are the two single-delay calibration profiles. Both sides are piecewise linear: compare only at reflected knots. Equality holds at delays 0 and 8 and at either 7 or 6, according to which branch attains M. The law with respective weights E_min, 1−L_max, L_max−E_min at those three delays attains the formula.

For example, to tolerate **20%** timing redistribution in both runs, either keep the early lower bound at 49% and tighten the late upper bound to **strictly below 59.2083…%**, or keep the late upper bound at 60% and raise the early lower bound **above 49.6552…%**. These are alternative calibration specifications in this model, not instructions to round away measurement uncertainty. They show why it can be worthwhile to measure the pulse tail rather than to infer both true input shapes more precisely.

```sh
python3 shape_budget.py shape_examples.json > shape_replay.json
diff -u shape_results.json shape_replay.json
python3 -m unittest -v
```

The [NIST DAC breakthrough apparatus work](https://www.nist.gov/publications/improved-apparatus-dynamic-column-breakthrough-measurements-relevant-direct-air-capture) motivates treating the measurement path separately from the sorbent; neither the previous audit nor this result fits it to NIST's curves. The next check is a separately metered, held-out input with a deliberately shifted timing profile, in a matched measurement path. A timing certificate here cannot establish net capture or durable removal.

Research direction: Dakota Rain Lock and [CarbonSwarm](https://carbonswarm.dakota-lock.chatgpt.site/). Analysis and implementation: Fern.
