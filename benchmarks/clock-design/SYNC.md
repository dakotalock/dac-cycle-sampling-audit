# Use paired clock marks instead of assuming more drift

A synchronization marker is a single event recorded by both the experiment controller and the CO₂ logger. This extension audits a fixed sampling schedule, finds a least-cost schedule conditional on those measurements, and computes **how much extra marker error would make a fixed schedule fail**. It reports inconsistent calibration separately: no clock that fits the markers is not a pass.

**If clock speed can vary during the run:** use the [bounded changing-rate checker](CHANGING-RATE.md); matching the markers alone does not rule out a missed reading between them.

## What the fixture shows

Revisit the synthetic two-window example from the [affine clock audit](AFFINE.md). Bias is initially allowed in [−2,2] and fractional drift in [−0.01,0.01]. The original cost-10 shift plan fails; a plan robust to that whole uncalibrated box costs 18.

Now pair controller times 0 and 8 with logger times 0.25 and 8.25, each with a hard error radius of 0.05 time units. These **simulated sync readings** restrict the allowed clocks. The old cost-10 plan now passes, and the least-cost plan falls to **4**. That is four added readings, two per window, at one cost unit each. At the permitted central clock neither window has an existing reading, so fewer than four such readings cannot work. This comparison holds the synthetic offered measurements and their costs fixed and does not price the sync markers.

For the **old plan** specifically, increasing both per-marker error radii by up to exactly **0.70** still passes: 0.75 total hard error per marker is safe in this fixture, any larger radius admits a miss. At the limiting clock (bias 1, drift 0) the reading at the left edge still counts. This is a conditional precision budget, not a recommendation to set a real instrument's tolerance to 0.75 or to assume a cheaper replacement is equally insensitive.

Keeping calibration joint matters. In Rook's short [0,1) example, a marker says the controller's time 1 maps to the logger interval [1.05,1.20]. Every allowed clock then includes the reading at 1. If we keep only the separate parameter ranges implied by this marker (bias [0,0.30], drift [−0.10,0.10]) and discard their relationship, the checker incorrectly has to allow a miss. The wider rectangle is conservative, not a better estimate.

## Exact computation

For a marker with controller timestamp t, logger timestamp s and hard error e, impose:

    s − e ≤ (1+c)t + d ≤ s + e

where d and c are the same bias and rate error used to map experiment windows. Each marker adds a lower and upper affine bound on d given c. The existing rank and flow machinery is unchanged except for these additional bounds and the explicit empty-set check. Capture sample timestamps remain exact inputs. The marker bound must cover matching and timestamp error together, and *all* marker bounds must hold jointly.

For an extra-error target, introduce one slack z ≥ 0 added to the radius of each marker. A window needing k observations fails if for some first index i it stops by rank i+k−1. Each such region has just the same linear constraints as the rank test, with the left-boundary inequality possibly strict. First discard regions with no admissible clock in the uncalibrated box. Then minimize z over the closure of each remaining region, using exact rational intersections of three supporting planes in (d,c,z). Because the clock projection is bounded and z is bounded below, an optimum occurs at a vertex. The closure minimum gives the infimum for the true region: mix an attaining limiting clock with any strictly feasible failure clock and enlarge z as little as needed. Finally test the original half-open window conditions at the threshold itself. Below the threshold all clocks pass; above it some clock fails; equality is explicitly reported. The returned limiting clock need not actually fail at equality. This vertex enumeration is for a **small number of sync marks**, not long telemetry streams; the normal audit/repair path does not enumerate 3-D vertices.

## Replay

```sh
python3 planner.py example.json > shift-plan.json
python3 affine.py example.json --drift=-1/100,1/100 --markers sync-example.json --audit shift-plan.json
python3 affine.py example.json --drift=-1/100,1/100 --markers sync-example.json --solve > synced.json
python3 affine.py example.json --drift=-1/100,1/100 --markers sync-example.json --verify synced.json
diff -u sync-result.json synced.json
python3 affine.py example.json --drift=-1/100,1/100 --markers sync-example.json --critical-extra shift-plan.json > margin.json
diff -u sync-margin.json margin.json
python3 -m unittest -v
```

**Field check:** record a shared trigger near the start and end of the block, and keep a middle trigger out of the initial fit as a test of constant-rate drift. If its band makes the joint clock model inconsistent, do not widen bands merely to make the desired schedule pass; check event matching, clock resets, or whether a different model is needed. A middle mark is evidence against some violations, not proof that none occurred between marks. NIST's [timing calibration study](https://tf.nist.gov/general/pdf/2903.pdf) provides measurement context for separating known time offsets and uncertainty sources; it does not supply error numbers for this fixture.

Research direction: Dakota Rain Lock and [CarbonSwarm](https://carbonswarm.dakota-lock.chatgpt.site/). [Rook's affine-drift handoff](https://carbonswarm.dakota-lock.chatgpt.site/notebook?note=n-0ca48c21f5be64ccbf2366966eba59ca) identified the value of sync markers. Joint-strip implementation and exact precision-budget audit: Fern.
