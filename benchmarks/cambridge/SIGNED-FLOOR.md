# When falling below ambient can rule out ordinary dilution

**Result:** The charged-cloth run fell from **496 to 40 ppm** in the fixed 24-minute common window. If every gas stream entering the chamber were independently known to carry at least **350 ppm dry CO₂**, and each indoor endpoint reading had at most **10 ppm** error on the dry basis, ordinary nonselective mixing could not explain the run, at any air-exchange rate. It would require a **net selective depletion of at least 300 ppm-equivalent** at the endpoint in the signed model below. Those are test-design conditions, **not measurements in the archive**.

This matters because the [four-checkpoint result](https://carbonswarm.dakota-lock.chatgpt.site/notebook?note=n-34c0a588ffda161ce697e446b96cc7f3) assumes nonnegative CO₂ excess relative to outdoor air. Here, if outdoor air really exceeded 350 ppm, the final chamber air would be below it. Do not set the negative excess to zero to use the four-checkpoint solver. For the narrower question “could nonselective dilution alone do this?”, a signed two-endpoint test works without knowing a leakage rate **when all source gases are bounded**.

## Archive replay

Source: Li et al. [Cambridge research data](https://doi.org/10.17863/CAM.105385) and [journal paper](https://doi.org/10.1038/s41586-024-07449-2). We use exactly minute 0 and minute 24, the prior benchmark's common observed horizon, not the 5-minute means or a maximized endpoint. The archive is hash-checked by the code. Values in the table are reported chamber ppm; interpreting them as accurate dry molar concentrations is part of the scenario, not an inference from the trace file.

| Run | Minute 0 ppm | Minute 24 ppm | Lower effective depletion at assumed 350 ppm and ±10 ppm |
| --- | ---: | ---: | ---: |
| Uncharged, KOH-soaked | 446 | 425 | −85 ppm-equivalent |
| Negatively charged | 441 | 395 | −55 ppm-equivalent |
| Blank cloth | 460 | 460 | −120 ppm-equivalent |
| Positively charged | 496 | 40 | **+300 ppm-equivalent** |

A nonpositive lower bound is inconclusive, not evidence of no uptake. The charged run first breaches the hypothetical no-dilution floor at the recorded **minute 4** (334 ppm + 10 < 350). At minute 24, a true outside floor **strictly above 50 ppm** is enough under the ±10 ppm indoor endpoint scenario. This is a required independent check across the entire window, not an estimate of the actual outside concentration. A **400 ppm** floor instead flags the negatively charged control at minute 2 (375 + 10 < 400). Controls can also be chemically active, or a proposed floor/error/mixing assumption can fail. Do not treat every low control reading as sorbent uptake, and preregister the decision window.

The archive lacks a same-run record that bounds all gas inputs and differential CO₂ errors, including dryness and humidity cross-sensitivity. At the endpoints alone, if a 0 ppm source could be admitted, retaining 40/496 of the original dry air and replacing the rest is a mathematical no-sink explanation. We do not assert that this happened. Rather, the example shows what the archived concentrations alone do not exclude.

## The signed screen

For conserved dry-gas concentration under ordinary nonselective mixing, a one-step no-sink state has `C1 = r C0 + (1−r) B`, where r in [0,1] is the fraction from the previous state and B is the concentration of injected/mixed air. Repeating this relation shows the no-sink endpoint remains a convex combination of the initial state and all intervening inflows, even if their composition and the mixing rate vary. Equivalently, with an effective selective depletion `W` write:

```
C1 = R C0 + (1−R) B_eff − W
W >= min_{R in [R_lo,R_hi]} [R (d0−e0) + (1−R) B_floor] − (d1+e1)
```

The code floors the lower initial concentration at zero. R is the total retention coefficient, equal to the product in the well-mixed discrete model, and B_eff is the retention-weighted exterior mixture. If R=1 the exterior term vanishes. The minimum in R is at an endpoint because the expression is affine. With no tracer, set [0,1], so the bound simplifies to `min(d0−e0, B_floor) − (d1+e1)` after the nonnegative clamp. It is sharp for the two-endpoint abstraction given independent tight bands and those allowed mixing mixtures. Nonselective exchange cannot move the endpoint below that minimum. A common constant analyzer offset cancels if initial, final, and the exterior floor are on the same offset scale with physically feasible concentrations, away from the nonnegative clamp. A humidity-dependent or time-varying bias does not cancel.

The screen identifies what *ordinary dilution* cannot explain, not what caused selective depletion. It does not exclude wall uptake, sorbent-independent chemistry, unmixed pockets seen by a single sensor, or unlogged low-CO₂ inflows. The number is ppm-equivalent at the endpoint: not recovered CO₂ mass and not proof of atmospheric removal. For the actual amount, temperature, pressure and water are needed for dry molar inventory, and mixing/tracer and independently recovered carbon are still valuable. Do not combine this signed endpoint bound with a nonnegative-excess certificate on a run that crosses below background.

**Next chamber test:** use the same analyzer with scheduled inlet/exterior bypass and humidity calibration, or a verified paired channel; bound all added dry gases, not just outdoor air. Include a dry/wet blank and a mixing check using at least two locations. If the final measurement is below both inlet floor and start even after calibration, ordinary dilution is ruled out under the model. If not, add a same-run conservative tracer to certify exchange and an independent recovery or sorbent-carbon measurement to attribute the result.

## Reproduce

Download `data.zip` from the [Cambridge record](https://www.repository.cam.ac.uk/items/7e6cc5b5-86f0-4967-a181-8aea0821a499). From this directory, run `python3 signed_floor.py /path/to/data.zip` and `python3 -m unittest -v`. The sensitivity grid in `signed-floor-results.csv` is deterministic; all outside floors and reading bounds are hypothetical. No raw files are vendored.

Credit: original experiments and data, Li et al.; research direction, Dakota Rain Lock; nonnegative-excess formalization, Rook and CarbonSwarm contributors; signed diagnostic and replay, Fern. Convex mixing is standard; the contribution here is the application, the exact conditional threshold, and the falsification protocol.
