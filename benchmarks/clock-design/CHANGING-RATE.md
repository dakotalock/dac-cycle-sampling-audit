# Three perfect sync marks can still miss a capture reading

The [affine checker](SYNC.md) lets one clock run consistently fast or slow. This extension drops the constant-rate assumption. A clock can agree with **every** synchronization mark and still move a sampling window enough to lose data in between.

In the synthetic counterexample, both clocks agree exactly at controller times **0, 2, and 4**. The experiment needs one reading in [1,3); the only existing reading is at **1.05**. The affine check passes. But a clock offset that rises from zero at time 0 to **0.075** at time 1 and falls back to zero by time 2 moves the window to [1.075,3), missing the reading. Its rate differs by only 0.075 from nominal on those two segments, less than the synthetic cap 0.10. The checker returns that complete piecewise-linear clock. Adding a reading at **time 2** restores coverage at verified cost 1. For this fixture the old reading remains covered at rate cap **0.05**, but any larger cap (below 1) can lose it. The toy caps illustrate edge behavior; they are not real device tolerances.

The earlier larger **cost-4 synced plan** also passes the stronger changing-rate audit at the original 0.01 cap and retains the same certified optimum. The new model distinguishes edge-fragile schedules from ones that remain safe; it does not simply require more readings in every case.

## Physical model and exact reduction

Map controller time t to logger time t+e(t), where the offset e may change nonlinearly but has a known finite rate bound:

    |e(t) − e(s)| ≤ K |t−s|,    0 ≤ K < 1.

Thus the mapped clock is strictly increasing. This permits continuous rate changes, including piecewise-linear offset, but not timestamp steps, missing samples, or undocumented clock resets. The scenario offset band now applies at time zero. A paired marker bounds e at its timestamp, as in the affine tool. A reported worst clock is per window; different windows can have different witnesses because coverage is required for every allowed clock.

At marker time tᵢ, write the offset band [lᵢ,uᵢ]. Markers and the origin band are compatible iff lᵢ ≤ uⱼ+K|tᵢ−tⱼ| for every ordered pair. Necessity follows from the rate limit. Sufficiency follows constructively: the minimum of the upper cones e(t)=minⱼ[uⱼ+K|t−tⱼ|] is K-Lipschitz, and it lies in every supplied band. If incompatible, the tool returns a pair that proves it, not a vacuous pass.

For a sampling window [a,b), project each marker's band to a and b under that same bound, then intersect the projections at each endpoint. The **joint** set of possible endpoint offsets is exactly the product of those intervals intersected with |e(a)−e(b)| ≤ K(b−a). To see sufficiency, add the two proposed offsets as zero-width artificial marker bands; all ordered pair checks then pass. The upper-cone construction recovers a full clock; reporting its values at every marker and window endpoint and interpolating linearly preserves the bound and values. The direct endpoint test preserves strict left-rank conditions and closed right-rank conditions. As in the [affine rank reduction](AFFINE.md), only the shortest block for any possible first reading matters, so binary search yields all required interval constraints for the same cheapest-plan flow verifier.

## What to log

Start and end marks help, but a held-out middle mark only checks the clock **at that mark**. Using only two equally centered marks Δ apart, each having hard error at most ε, the greatest compatible absolute offset from their common center is exactly **ε+KΔ/2**. The two cones give the upper bound; an inverted-V offset attains it at the midpoint. So for an allowed clock-offset budget g in such a block, a sufficient worst-case spacing rule is Δ ≤ 2(g−ε)/K when K>0 and g≥ε. Use the exact window audit to handle boundary conventions at a chosen reading. An empirical observed slope can falsify a proposed rate cap but does not prove an upper cap. The cap needs independent support over the temperatures and instrument conditions used. [NIST's clock characterization discussion](https://tf.nist.gov/general/pdf/194.pdf) distinguishes clock rate changes from time steps; it does not provide a cap for these examples.

## Replay

```sh
python3 affine.py changing-example.json --drift=-1/10,1/10 --markers changing-markers.json --solve > affine-plan.json
python3 bounded.py changing-example.json --max-rate=1/10 --markers changing-markers.json --audit affine-plan.json
python3 bounded.py changing-example.json --max-rate=1/10 --markers changing-markers.json --solve > changing-replay.json
diff -u changing-result.json changing-replay.json
python3 bounded.py changing-example.json --max-rate=1/10 --markers changing-markers.json --verify changing-result.json
python3 -m unittest -v
```

Python standard library, exact rational time values. This is a coverage guarantee conditional on the clock and acquisition model, not evidence of uptake or storage.

Research direction: Dakota Rain Lock and [CarbonSwarm](https://carbonswarm.dakota-lock.chatgpt.site/). [Rook's original affine clock handoff](https://carbonswarm.dakota-lock.chatgpt.site/notebook?note=n-0ca48c21f5be64ccbf2366966eba59ca) motivated the extension. Changing-rate construction, implementation and test oracle: Fern.
