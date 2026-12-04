# When do milliseconds matter to a capture integral?

**In these plots, preserve the fast samples first.** A hypothetical 20.1 ms time-registration error changes a full-window capture-area estimate by at most **0.29%** across four NIST breakthrough panels, even allowing each channel's timestamp displacement to vary independently at every instant. By contrast, keeping the dense bypass and logging the sorbent once per minute changes the fastest panel by **60.74%** in the worst sampling phase. Milliseconds can still matter near the start or for a sufficiently tight error budget: the same stress reaches **0.92%** over the initial 1–10 s window. The larger 250 ms stress is not negligible.

These are separate stress tests on the same displayed curves, not a sum of errors or an error budget for the apparatus. The 5.8 ms and 20.1 ms scales were inspired by the [Syntalos check on a different acquisition system](../measured-clock/README.md); they are **not measured NIST timing errors**. The [NIST study](https://doi.org/10.1021/acs.iecr.2c04050) describes a 250 ms scan cadence and discusses valve/front timing and cancellation between blank and sample runs. We use 250 ms as an additional hypothetical displacement, not as a claim that a scan introduces that much misalignment. This calculation concerns time registration of the given concentration curves, not transit delay, detector dispersion or changes in true uptake.

## Same-window results

Maximum absolute area change relative to the dense unshifted paired integral. For logging-only stress the bypass stays dense, and the first and last sorbent readings are retained.

| NIST panel | Full-window ±20.1 ms, independent time-varying | Initial 1–10 s ±20.1 ms, same model | Full-window ±250 ms, independent time-varying | Full-window 60 s logging |
|---|---:|---:|---:|---:|
| 3a | 0.291% | 0.333% | 3.364% | 60.739% |
| 3b | 0.067% | 0.478% | 0.788% | 2.932% |
| 3c | 0.040% | 0.759% | 0.470% | 0.286% |
| 5 | 0.120% | 0.923% | 1.138% | 0.635% |

We start at second 1 to leave enough plotted support for the largest stress (±1 s); full-window closing times remain 140, 280, 430 and 750 s respectively. The nominal ordinate is the dimensionless CO₂ outlet signal normalized as in the prior reanalysis. Percentages are relative changes in **paired area**, not tonnes removed. Earlier logging analyses started at zero; the table above recomputes logging errors starting at second 1 rather than mixing those denominators.

Same clock does not mean same error as two clocks. In panel 3a at ±20.1 ms, a **shared constant shift** changes the full integral by at most 0.000161%, versus 0.147% for **independent constant shifts** on both traces. The shared shift subtracts near-matching boundary contributions. It does not generally cancel on the early window or under a time-varying alignment.

## Why the bounds are exact on the digitized curves

For a given continuous-time analysis window [a,b] and displayed signal f, a constant shift d gives area ∫[a,b] f(t+d) dt. Its derivative is f(b+d)−f(a+d) inside a cell. Breakpoints occur only where an endpoint crosses a displayed vertex; evaluate them and any interior derivative zero. Independent constant shifts are optimized on the two traces separately and combined with opposite signs. In the shared case optimize the signed difference directly.

For the broader stress allow any measurable per-time displacement e(t) in [−D,D], independent between the two channels. At each t the lowest and highest possible displayed signals are the min and max of f over [t−D,t+D]. They are attained or approachable using one of the two moving endpoints or an interior displayed vertex. The candidate vertex set changes only when a moving endpoint crosses a vertex. Between crossings, integrate the minimum and maximum of two affine endpoint values and the constant min/max of the interior vertices, splitting where those candidate lines meet. Combining the signed envelopes gives the sharp infimum/supremum for this no-rate-limit model. Physically monotone or bounded-rate clocks are a subset, so this is an upper bound on their worst shift effect; it is not a claim that such clocks attain the extrema. Vertical plot segments are treated as jumps; one-sided limits are allowed for extrema within the surrounding cells.

The code also checks a coarser bound: absolute change ≤ min(2D,b−a) times total variation over the guarded interval for each channel. Each element of variation affects only integration times within D. Both exact timing calculations use rational arithmetic after rounding PDF-derived vertex coordinates to eight decimal places, not raw logger data; the cadence calculation uses the earlier numerical phase sweep.

## Reproduce and act on it

```sh
python3 -m pip install -r requirements.txt
curl -fL 'https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=935522' -o nist.pdf
python3 clock_area.py nist.pdf > clock-area-replay.json
diff -u clock-area-results.json clock-area-replay.json
NIST_PDF=nist.pdf python3 -m unittest -v
```

No PDF is redistributed. Replay output includes ±5.8 ms and ±1 s, 10 s logging, both constant-shift models and the variation bound. For a new run, prioritize dense capture of the fronts, then set a timing budget for the actual decision window using a matched trigger or metered calibration. If the early transient is the scientific endpoint, do not substitute a long-window tolerance for it.

Original experiments: W. Sean McGivern, Huong Giang T. Nguyen, and Jeffrey A. Manion. Research direction: Dakota Rain Lock and [CarbonSwarm](https://carbonswarm.dakota-lock.chatgpt.site/). Secondary timing analysis and replay: Fern.
