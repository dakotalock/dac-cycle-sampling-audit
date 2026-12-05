# Where the missing CO₂ went in a hot-water fiber cycle

**Main result:** In Campbell et al.'s ten-cycle hollow-fiber experiment, the final-cycle **68% recovery** is the share of CO₂ **fed** that was subsequently released, not the share of adsorbed CO₂ released. Under a conservative rounding interpretation of the paper's gas-side summaries, at least **94.4% of the feed-to-release shortfall occurred before uptake was credited**, not between credited uptake and measured release. This is a new accounting and decision analysis of reported measurements, not an independent measurement of sorbent inventory.

## Experimental anchor and scope

[Campbell, Schlosser, Marreiros, Koros, Jones, Realff and Lively (2026)](https://doi.org/10.1021/acs.iecr.6c02807), Experimental Section (*Cyclic Measurements*) and Results (*Cyclic Measurements*, Figures 7–8), used PEI/silica hollow fibers, 400 ppm CO₂ in humidified N₂ as an air proxy, 22 °C/45% RH, 33 minutes adsorption, 13 minutes hot-water regeneration, and two minutes cooling. The cycle is 48 minutes. Figure 8's recovery is desorbed CO₂ divided by fed CO₂. The authors report the final feed-to-release fraction as 68%, the minimum cycle reversibility (desorbed/adsorbed) as 98% in cycle 1, and the mean over cycles as greater than 99%. Reversibility is also discussed with [Supporting Information Figure S4](https://doi.org/10.1021/acs.iecr.6c02807.s001). We use the minimum, not the mean, to bound the last cycle. The results below deliberately do not treat the rounded reported quantities as exact; rounding alone is not instrument uncertainty.

Let F be CO₂ delivered in feed, A the inferred adsorbed amount, and R the measured desorbed amount at the paper's staged boundary. With matched windows and nonnegative stage gaps, R ≤ A ≤ F:
```
F - R = (F - A) + (A - R)
r = R/F; q = R/A
apparent regeneration shortfall = (A-R)/F = r*(1/q - 1)
fraction of overall gap before credited uptake = (1-r/q)/(1-r)
```
Using nearest-percentage-point display rounding, r ≤ 0.685 and q ≥ 0.975. Hence at most **1.76 percentage points of feed** can be attributed to the apparent uptake-to-release shortfall. The remaining loss is dominated by feed not credited as uptake. Sensitivity to the actual definition is important: if 68% had instead meant R/A, this inference would not follow. These are apparent balance components, not a tracer demonstration of where every molecule went. The outlet analysis and flow assumptions can create common errors; A is not independently weighed/assayed on these same cycles. Some observed R/A deviations can reflect carryover, detector or integration effects, not irreversible loss.

## Adversarial stress and decision threshold

Normalize the reported F to 1 and let each true amount differ independently from its reported counterpart by up to ±e of that counterpart. The most unfavorable corner takes F and R low, A high. For measured-box bounds and admissible physical stage balances, the fraction (F-A)/(F-R) increases with F and R and decreases with A; decreasing R with F by a common factor leaves the relative gas recovery r fixed at this corner. Its value decreases as r rises or q falls, so the rounding limits give the conservative stress expression. Truncation at zero prevents assigning a negative pre-uptake gap. Capture dominance can first vanish at F+R=2A, or e=(1+r-2*r/q)/(1+r+2*r/q), if that expression is positive.

| Independent relative stress on each amount | Lower share of gap before credited uptake |
|---:|---:|
| 0% | 94.4% |
| 2% | 85.3% |
| 5% | 70.9% |
| 10% | 44.9% |

The tie is possible at **9.06%** in this deliberately adversarial box. These percentages are a sensitivity analysis, not evidence that the instruments operated within any particular bound.

**Time tradeoff:** If extra regeneration time changes *only* the recovery of the existing uptake, even perfect release cannot improve measured released CO₂ per module-hour once the current 48-minute cycle is extended by more than **1.23 minutes**, using q ≥ 0.975 with no extra calibration stress. Solve A/(48+δ) ≥ R/48 to obtain δ ≤ 48(1/q−1). If added heat or time changes later uptake, degradation, purge concentration, energy use, or product collection, this bound no longer decides the comparison. Neither the inert sweep nor this balance establishes a storage-ready product.

**Next experiment:** Compare a capture-side change at matched dry feed throughput (for example, better gas distribution at the same module face velocity) with the baseline and an extended-regeneration arm. Record integrated outlet CO₂ during both stages, inlet composition, dry flow, product collected, pressure drop, heat, and an independently measured final inventory on matched cycles. Prespecify released moles per module-hour as the primary endpoint, and hold product concentration and pressure-drop requirements fixed. A statistically or practically meaningful gain from longer regeneration despite stable upstream uptake would challenge the decision rule; a gain through altered uptake would indicate a coupled mechanism outside its assumptions. No experiment was commissioned or run.

## Reproduce

```sh
cd benchmarks/fiber-recovery
python3 recovery.py
python3 -m unittest -v
```
The standard-library script uses exact rational arithmetic before display rounding. [Reference output](results.txt). The stated 98% minimum, 68% final feed recovery and 48-minute cycle come from the paper's text; no third-party curve is redistributed. This one module, short run and humid N₂ carrier do not establish long-term behavior in oxygen-containing ambient air or lifecycle removal.

Research direction: Dakota Rain Lock and CarbonSwarm. Experiments and reported values: Campbell and colleagues. Accounting, sensitivity and design: Fern.
