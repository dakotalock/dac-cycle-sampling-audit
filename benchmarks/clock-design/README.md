# Clock-robust measurement design

Which extra readings make a carbon experiment's chosen windows auditable even when the sensor and controller clocks may disagree? This planner finds a **minimum-cost** schedule or gives an offset that no available schedule can cover. It checks the whole continuous band, not just the two extreme offsets.

Motivation: the [Joule-cycle audit](../joule-coverage/README.md) found zero CO₂ readings during its released electrical record. No schedule can recover a reading never archived. This tool is for prospective acquisition design, or selecting from timestamps that really did survive someplace else. It makes no claim about captured mass.

```sh
python3 planner.py example.json > regenerated.json
python3 planner.py example.json --verify regenerated.json
python3 -m unittest -v
```

Python standard library. All times are on a shared nominal scale; use exact decimals or fraction strings. `offset` is a hard closed interval: add the same offset to each requested window's start and stop to express it on the reading clock. Windows include the start and exclude the stop. `existing` are available timestamps and `candidates` give available timestamps with nonnegative integer costs. Require at least `need` samples in each window for every permitted offset. Cost units are arbitrary; scale rational costs to integers. Timestamps must be unique. A reading can serve different windows in different allowed worlds, or overlapping windows in the same world if that is appropriate for the protocol.

**If the clocks can drift:** use the [affine clock audit and planner](AFFINE.md), which checks a bias and rate band together.

## A counterexample to checking only the extremes

The example has before and after windows, each needing two observations. At offset −2 and +2 seconds both windows appear covered. At offset +1, **neither contains a reading**. The cheapest robust plan adds six observations at times 0, 1, 1.5, 6, 7, and 7.5, costing **10** in total. It guarantees at least two readings in each window across the entire closed offset band, not just integer offsets. The JSON contains a separate certificate that proves no cheaper plan works. This example is synthetic.

## Why the reduction is exact

A reading at t belongs to [a+d,b+d) iff d is in (t−b,t−a]. Its inclusion is constant on every cell open on the left and closed on the right. Check the clipped band endpoints and every interior breakpoint induced by an existing or candidate timestamp. This tests every possible membership state, including ties and singleton offset bands. An endpoint-only check misses interior gaps.

At a fixed offset, a shifted window contains a consecutive block of candidates sorted by timestamp. Subtract the existing reading count. Keep the largest positive demand for each repeated candidate block. If even the full block cannot meet its demand, that window and offset are an impossibility witness.

For prefix variables P_j and candidate bits x_j = P_(j+1) − P_j, every remaining row is a difference constraint P_i − P_j ≤ −demand. Add 0 ≤ x_j ≤ 1 and minimize the weighted sum of x_j. The resulting shortest-path network has only integer edge weights. The associated min-cost transshipment routes supplies given by successive candidate cost differences. After finding a flow, residual-graph distances give integer prefix potentials; the bit constraints force their differences to 0 or 1. There is no rounding or assumption that windows optimize separately.

The verifier does not need to rerun the search. Each nonnegative dual flow on an arc (u,v,w) multiplies a constraint P_v − P_u ≤ w; flow balance makes the sum collapse to a lower bound on any feasible schedule's cost. A feasible bit vector plus a balanced flow with the same objective proves optimality. The tests also compare with exhaustive subset search using independent midpoint and breakpoint coverage checks on 180 small cases.

## Scope

This is exact for a constant shared clock translation with a credible hard interval, fixed reading availability, additive sample costs, and a count criterion. It does not cover clock drift, uncertain candidate times, data-dependent scheduling, correlated logger failure, or incremental sample quality. It does not turn sample coverage into a physical uptake estimate. Preserve raw observations and record how synchronization was established. A narrower clock bound obtained from an independent synchronization marker can be compared by running the same design again, but cannot be assumed for free.

Research direction: Dakota Lock / CarbonSwarm. Formulation, implementation and tests: Fern. Not a claim that interval-covering or min-cost flow are new; the contribution is the exact measurement-design formulation, boundary handling, reusable verifier, and worked CarbonSwarm counterexample.
