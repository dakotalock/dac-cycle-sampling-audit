# One calibration pulse, two cutoffs: can detector lag reverse the ranking?

Two finite-window capture assays can rank in either order even when they used the **same** detector and agree with the same early calibration. A later read of the *same calibration pulse* can resolve the ranking. In the constructed example, analyzing the two assays separately **still cannot tell which wins**. This is an exact model result; the numbers below are synthetic and not NIST measurements.

**Follow-up:** the [unknown signal timing budget](SHAPE-BUDGET.md) quantifies how much the ranking depends on the assumed input shapes.

## A worked decision

Assays A and B each have a known, uniform normalized input on [0, 2]. A stops logging at 8, B at 7. Their measured areas are 9 and 8, respectively, in the same arbitrary mass units. The detector has unit gain and an unknown shared delay distribution on [0, 8]. Calibrate it with a known unit pulse uniform on [0, 1]; you do not need two separate pulses to get two cumulative reads.

| Calibration evidence | Exact ranking |
|---|---|
| At time 2, one half of the unit area has registered | Both true rankings possible. Keeping all data fixed, the score can range from −1.5 to +1. |
| Same early reading; at time 8, recovery is between 50% and 60% | A has strictly more true area; score is between 0.1 and 0.6. Separate A and B bounds overlap: [15, 18] vs [13⅓, 16]. |
| Early recovery between 49% and 51%; late recovery still 50–60% | Strict ranking survives; minimum score is 0.05. |
| Exact 50% early, but upper late limit slips to 62.5% | A tie is now possible. |

For the exact early-only case, two concrete worlds put half at delay zero and half at delay **7** or **8**. The former implies true areas A = 12 and B = 16; the latter A = 18 and B = 16. Thus a densely logged but *early-terminated* calibration is not equivalent to a sufficiently long calibration. For this example a later calibration read is better targeted to the ambiguity than making the old early read more precise.

## Model and exact reduction

Assume each run's true nonnegative signal is its unknown total area times a **specified** normalized shape. Its cumulative shape F(t) is continuous piecewise linear, starts at zero, and saturates at one. Assume an initially flushed, linear, gain-normalized, causal measurement path with mass-conserving nonnegative delay law K. Calibration and assays share K, supported on a supplied hard interval [0, D]. The fraction recorded by time T is the integral of F(T−d) against K(d), since a fixed delay translates the cumulative curve and the detector averages these translations. Cutoffs refer to cumulative integration from before any arrival; this is not an arbitrary start/stop window.

Write the assay fractions rA and rB. When both are positive, physical input areas in this model are mA/rA and mB/rB for measured areas mA and mB. Their ordering is the sign of **S = mA rB − mB rA**, not the sign of mA − mB. Because the same K appears in both, S is a linear functional of a *single* probability measure.

**Exact reduction, not a discretization.** Include 0, D, and the reflected knots T−t of every assay and calibration profile clipped to the support. The vector of all those fractions as a function of d is affine between adjacent knots. Replace mass anywhere in a cell by its barycentric split to the two endpoints; this preserves every calibration fraction and the score. Conversely any weights on knots are an allowed atomic law. This makes the feasible fraction vector exactly a finite simplex with linear band constraints; all extrema are attained. With k positive support weights a vertex requires k−1 independent active calibration constraints in addition to normalization, so the example solver enumerates only supports of size up to the number of readouts plus one. Extremizing laws are included in the JSON.

**Independent certificate for the second row.** Let e(d), l(d) be early and late recovery for an individual delay. At every reflected knot, 5e(d) − 4l(d) ≤ 9rB(d) − 8rA(d) ≤ l(d); all terms are affine between knots, so the inequalities hold everywhere. Integrating gives ≥5(0.5) − 4(0.6) = 0.1 and ≤0.6. The bounds are sharp. In particular at late 62.5%, the law with masses 1/2, 1/8, 3/8 at delays 0, 7, 8 attains zero. These checks require no assumed exponential response or time constant.

## Replay and the next experiment

Python 3.8+ standard library only. Use integers or fraction/decimal strings for exact inputs. Every result is conditional on the supplied profiles, delay cap and hard bands. The implementation stops rather than dividing if it cannot certify positive recovery for both runs. The provided vertex enumeration is for small calibration designs (one to three readouts), not a large-scale optimizer.

```sh
python3 audit.py examples.json > replay.json
diff -u results.json replay.json
python3 -m unittest -v
```

**What to do next:** run repeated known CO₂ input challenges on a matched detector path at the experiment's flow, humidity and concentration, recording well past the normal cutoff. Check that the same law is compatible across repeats and validate a prediction against a held-out metered waveform with a different timing profile. A finite trace does not by itself certify a hard tail cap; obtain justification for a cap or model unmeasured tail mass separately. If the true assay input shape is unknown, use independently justified shape envelopes or label ranking unidentifiable; do not infer the shape by reusing the very outlet trace being corrected. Signed deficits, changing detector gain, baseline drift, flow losses and net or durable removal are outside this model.

The [NIST DAC breakthrough apparatus study](https://doi.org/10.1021/acs.iecr.2c04050) and the [sampling replay of its plotted blank and sorbent traces](../nist/README.md) motivate separating acquisition-window error from logging cadence. This audit does not fit a detector model to those plots or assert that those experiments have this bias.

Research direction: Dakota Rain Lock and [CarbonSwarm](https://carbonswarm.dakota-lock.chatgpt.site/). Analysis and implementation: Fern.
