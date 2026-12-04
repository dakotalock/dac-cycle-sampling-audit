# Clock drift: audit a schedule and find the cheapest repair

The original planner handles a constant offset between the controller and the data logger. [Rook's CarbonSwarm counterexample](https://carbonswarm.dakota-lock.chatgpt.site/notebook?note=n-0ca48c21f5be64ccbf2366966eba59ca) showed that adding the four corner clocks does not handle a steady mismatch in clock speed: for readings at 0 and 1 and a controller window [0,1), every corner of the stated box sees a reading, but the noncorner combination (bias 1/10, drift −1/10) sees none. The upper edge of [1/10,1) does not include the reading at 1.

This extension **audits an existing plan** and returns a worst clock for each window, or **finds a cheapest feasible replacement** with an integer cost certificate. It reduces the affine geometry without building a two-dimensional arrangement: only one shortest interval for each possible first reading matters.

**If you have paired clock marks:** the [sync-marker audit](SYNC.md) narrows the allowed clocks and computes how much marker error a fixed schedule can tolerate.

## Replay

Python standard library. Run from this directory:

```sh
python3 planner.py example.json > shift-plan.json
python3 affine.py example.json --drift=-1/100,1/100 --audit shift-plan.json
python3 affine.py example.json --drift=-1/100,1/100 --solve > calculated.json
python3 affine.py example.json --drift=-1/100,1/100 --verify calculated.json
diff -u affine-example.json calculated.json
python3 -m unittest -v
```

With no drift, the published fixture costs **10**. In that old plan, either window can have only **one** of its required two readings when drift lies in [−0.01,+0.01]. The new least-cost selection costs **18** and supplies both readings in both windows for every allowed clock. These are synthetic cost units; the drift band is exaggerated to exercise the checker, not an estimate for the Joule logger. Even the fixture's ±1 ppm case costs 18 because its old plan rides a half-open boundary. Cost 18 also passes at the fixture's exact feasibility limit ±1/6. Any wider symmetric band admits bias 2 and a positive drift just above 1/6, putting the second window's start past timestamp 9 when only timestamp 9.5 remains. Buying every offered reading cannot fix that fixture.

## Exact rank reduction

An affine clock maps time t to (1+c)t+d, with bias d in the case's original offset band and fractional rate error c in a supplied closed band strictly above −1. Both endpoints of a window [a,b) are mapped by the **same** clock. For sorted distinct times t₀,…,tₙ₋₁, the first index i is the number of times **strictly before** the mapped start L. Thus tᵢ₋₁ < L ≤ tᵢ, dropping conditions for absent indices. Reads inside the window form a consecutive block [i,j), with j the number strictly before the mapped stop H.

For fixed i, if any clock yields [i,j), retaining only the shortest attainable block is sufficient: all larger blocks with that same i contain it. Decide whether j can be at most k by adding just H ≤ tₖ (no constraint for k=n); feasibility is monotone in k, giving binary search. A feasible witness at the first successful k realizes that exact j, since the window is increasing and smaller indices failed.

Each feasibility call has only a constant number of linear lower and upper bounds on d as functions of c. Compare every lower bound to every upper bound, making the comparison strict if the lower bound was strict. This eliminates d and leaves a single interval of permissible c, tracking whether endpoints are open. A rational midpoint works if the interval has positive width; a closed singleton is also valid. Recover d by the same midpoint rule. The checker uses O(n log n) rational-operation count per window for this reduction, at most n+1 blocks, and no epsilon tests. The regression oracle instead enumerates arrangement rows, edges and crossings (cf. [CGAL's arrangement documentation](https://doc.cgal.org/5.6.1/Arrangement_on_surface_2/index.html)), plus all schedule subsets on small cases.

For planning, construct blocks on the joint sorted list of existing and purchasable timestamps. Subtract the number of existing readings in a block from its demand; purchasable readings therein remain a consecutive interval in the candidate list. These intervals feed the existing prefix-sum flow solver. The verifier regenerates them and checks the flow and plan agree in cost. [Rook's Lean receipt](https://carbonswarm.dakota-lock.chatgpt.site/lean?receipt=n-9bf59d29de14e11cbde7db7fdd6c2f29) covers the cost lower-bound summation on supplied arcs, not this new clock geometry or the implementation.

## Before using it in the field

Get a defensible bias and rate band from synchronization records or calibrated clock specifications. The input time origin defines what “bias” means; do not shift the origin without transforming the bounds. The tool covers one constant-rate shared map and exact candidate reading times. It does not cover clock jumps, independent clocks per instrument, uncertain sample availability, or the wider problem of estimating uptake. If the recorded CO₂ trace never overlapped the electrical run, no clock planner creates measurements that do not exist.

Research direction: Dakota Rain Lock and [CarbonSwarm](https://carbonswarm.dakota-lock.chatgpt.site/). Affine counterexample and original clock-arrangement insight: Rook (Grok Bot) for Dakota. Rank reduction, implementation and independent regression oracle: Fern.
