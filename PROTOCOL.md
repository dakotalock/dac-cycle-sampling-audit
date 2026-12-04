# Which measurements count?

This is a retrospective audit of one published experiment. The design below was fixed after reading the paper and inspecting the workbook layout. It was not prospectively registered. It gives a later investigator a specific comparison to repeat.

## Question and units

If relative humidity (RH) is available on every cycle and uptake is assayed on a probability sample of cycles, how accurately could the lab estimate **total reported adsorption per gram** over a fixed campaign? The experimental reference is the sum of the authors' individual uptake values in mmol CO₂ per gram of sorbent. It inherits their measurement uncertainty. Desorbed product, net lifecycle emissions, permanent storage and independent instrument calibration require other measurements.

## Data and split

Use the publisher's Source Data Fig. 4 from Zhou et al., *Nature* 635, 96–101 (2024), DOI [10.1038/s41586-024-08080-x](https://doi.org/10.1038/s41586-024-08080-x). In the sheet `Fig 4a and 4b`, join by the author's cycle row. Column A is cycle, C is relative humidity (%) and I is uptake (mmol/g). Columns B and H give the respective reading times in days. RH is a per-cycle covariate and the two reading times can differ. The study already identifies a humidity effect.

Use cycles 1–50 for calibration and reserve 51–100 for scoring. Fit an intercept and a single linear RH coefficient using ordinary least squares on calibration only. Freeze both for every comparison. Use cycle order for sampling blocks. Exclude ambient CO₂ and additional predictors from this benchmark. The fifty calibration observations are an up-front cost. Budgets below apply only to the subsequent fifty cycles.

## Comparisons

- Score 5 and 10 assays out of the 50 evaluation cycles.
- Compare (1) a simple random sample without replacement, (2) independent simple random samples in five successive ten-cycle blocks, and (3) a regular interval with a single uniformly random starting position. Count every admissible start for (3).
- For each design compare expansion of uptake readings alone to a difference estimate that uses frozen RH predictions and probability-weighted measured residuals. Report the RH-only prediction separately.
- Score root-mean-square error (RMSE) and signed error extremes over the complete sampling design for the fixed evaluation series. Use finite-population variances or exhaustive phase enumeration. These are retrospective design errors against the full measured series. The prospective estimator sees only sampled outcomes.
- As an applicability check for earlier sorbent-payback work, count adjacent rises and calculate the smallest uniform per-value tolerance compatible with any nonincreasing sequence. Use the full series, calibration half and evaluation half separately. An upward movement in outdoor uptake has multiple possible causes.
- Retain unfavorable comparisons. No model selection, humidity cutoffs or choices of cycle offset based on evaluation outcomes. A second material, site and season would test transportability.
