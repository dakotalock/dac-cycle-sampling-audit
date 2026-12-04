# Methods and interpretation

## Experimental reference

Zhou et al., “Carbon dioxide capture from open air using covalent organic frameworks,” *Nature* **635**, 96–101 (2024), report an outdoor-air test from January 18 through February 6, 2024. Cycles switched to regeneration at a downstream adsorption breakthrough threshold of 300 ppm CO₂. The source column is labeled uptake in mmol/g. The paper describes the per-cycle quantity as CO₂ productivity. Summing fifty cycles gives gross adsorption per gram of the same sorbent. [Study](https://doi.org/10.1038/s41586-024-08080-x)

The script reads sheet `Fig 4a and 4b` from the publisher's Source Data Fig. 4 workbook. It checks byte-level identity, column labels, complete finite values and cycle order. It uses the RH and uptake on the same source row. Their reported timestamps differ by 47.75–68.67 minutes. The auxiliary input represents a cycle-level humidity reading. On a different apparatus, the timing and representativeness of the humidity reading would need a new check.

| Source field | Worksheet column | Use |
|---|---|---|
| Cycle | A | Chronological sampling unit |
| RH reading time, day | B | Source timing check |
| Relative humidity, % | C | Available on every evaluation cycle |
| Uptake reading time, day | H | Source timing check |
| CO₂ uptake, mmol/g | I | Sampled outcome and retrospective reference |

Source file SHA-256 is `c066dacabe0c99c3a93c60df0d3781f7db81710b68cd431ad76bdb95dffb9df5`. The public repository contains our derived summaries. The workbook and example observations are materialized locally by the reproduction command. [Original workbook](https://static-content.springer.com/esm/art%3A10.1038%2Fs41586-024-08080-x/MediaObjects/41586_2024_8080_MOESM5_ESM.xlsx)

## Prediction and design-based correction

Let each cycle have humidity $x_i$ in percentage points, uptake $y_i$, and fixed prediction $p_i=a+b x_i$. On cycles 1–50 the unweighted least-squares fit gives $a=0.69176794$ and $b=0.01602349$ mmol/g per RH percentage point. The coefficients are held fixed. Each evaluation cycle is weighted equally because the target is cumulative uptake over completed cycles.

For a block $h$ with $N_h$ cycles, randomly select $m_h$ distinct cycles without replacement. Draw blocks independently. With sampled residuals $r_i=y_i-p_i$, the difference estimate is

$$
\widehat T = \sum_{i=1}^N p_i + \sum_h N_h\bar r_{s,h}.
$$

The sample mean within each block has expectation equal to that block's population mean. This yields the measured finite-population total in expectation for any fixed predictions, including predictions systematically too high. The same calculation with $p_i=0$ gives the uptake-only estimator. A single simple random sample is the one-block case. This reasoning requires that all assigned assays be observed, every unit has its specified sampling probability, and the act of sampling leaves the underlying sequence unchanged. Selective assay failure, common instrument bias and destructive sampling would require separate treatment. [Horvitz and Thompson (1952)](https://doi.org/10.1080/01621459.1952.10483446) · [Särndal (1980)](https://doi.org/10.2307/3315229)

With finite-population variance $S^2_{r,h}$ (denominator $N_h-1$), the variance of the total estimator over random draws is

$$
\sum_h N_h^2(1-m_h/N_h) S^2_{r,h}/m_h.
$$

Taking the square root gives the reported design RMSE since the estimate is design-unbiased. For live assays the CLI substitutes the sample variance in each block to estimate this variance. A fully assayed block contributes zero. The square root estimates the standard error from a single draw. Interval coverage would require a separate assessment. Signed error extremes for retrospective random sampling follow by choosing the $m_h$ smallest or largest residuals in each block. Each extreme is attainable. For systematic sampling the interval divides 50 exactly. A common random offset selects the same position in each successive interval. Every cycle has the same inclusion probability, but the offsets are coupled. The code enumerates all offsets with equal probability for the RMSE and extremes.

## Why the same humidity adjustment can help or hurt

This secondary diagnostic was derived after scoring the prespecified comparisons. For a particular sample let $e_y$ and $e_x$ be the errors from expanding the sampled uptake and humidity totals, respectively. The assisted error is $e_y-b e_x$. For these designs the intercept cancels. With variance and covariance taken over the sampling design, the change in mean squared error is

$$
b^2\operatorname{Var}(e_x)-2b\operatorname{Cov}(e_x,e_y).
$$

For positive variance and covariance, a positive slope improves RMSE up to $2\operatorname{Cov}(e_x,e_y)/\operatorname{Var}(e_x)$. At that boundary the two methods tie. In the ten-assay evaluation the crossovers were **0.02347** within independent time blocks and **0.00745** for every fifth cycle. The frozen coefficient **0.01602** sits between them. Regular sampling produced relatively well-balanced raw uptake totals across the five offsets. The fitted correction overshot the amount that their humidity imbalance warranted. These crossover slopes require the full evaluation record and explain this result retrospectively. Using them to choose the reported predictor would leak outcomes. [Design-specific moments and crossover slopes](results/slope_diagnostics.csv)

## Smallest excursion from a nonincreasing series

For an observed sequence $y_1,\dots,y_N$, the smallest $\epsilon$ for which some nonincreasing $z$ satisfies $|z_i-y_i|\le\epsilon$ equals half the largest upward excursion $\max_{i<j}(y_j-y_i)_+$. Any rising pair needs twice its allowed error to cover the rise. Conversely $z_i=\max_{j\ge i}y_j-\epsilon$ is nonincreasing and stays within the stated tolerance at every cycle. For all 100 cycles the largest rise was 0.28480 mmol/g from cycle 6 to 44. In cycles 51–100 it was 0.25618 from 59 to 65. These excursions quantify variability in outdoor uptake. Separating instrument uncertainty from intrinsic material degradation would require controls.

## What would test this result next?

Archive the coefficients, assay budget, schedule and estimand before a second outdoor campaign. Measure every cycle on the reference instrument, blind the analysis to the unsampled outcomes, then unmask them to score the total. Include the cost of any additional humidity logging and of the calibration assays. The present study tests one historical run on one sorbent. The reference comes from the same experimental measurement chain, so hardware accuracy, endpoint drift, product recovery and durable removal need independent evidence.
