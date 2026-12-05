# Can a smarter regeneration schedule shrink the heat buffer?

**Question.** For the same number of unbroken regeneration blocks, which heat shortage determines useful buffer size? Does adaptive scheduling save anything beyond a good fixed schedule? This is a bounded computational design audit, not field evidence or a claim of priority. Published [weather-aware dispatch](https://www.sciencedirect.com/science/article/pii/S0306261926002308) and [strategic deployment](https://www.sciencedirect.com/science/article/pii/S1750583626001751) work include much richer models. The contribution here is a simple checkable bottleneck certificate and a negative-control comparison against a fixed schedule near solar noon.

## Exact minimum for a specified repeating draw

Let h[t] be maximum useful heat available in slot t, d[t] required heat, x[t] stored useful heat at the start of t, and B installed useful capacity. Use heat immediately or store it with any surplus curtailed. Assume no losses or transfer-power limits first. Write g=d−h. If the full-period gap is positive then no finite cyclic inventory works. Otherwise B* is the maximum of zero and the summed g over every cyclic contiguous interval of length at most one period. This is the binding window, not the largest single-hour deficit in general.

Necessity: before any interval, inventory is at most B; heat in that interval cannot cover a larger summed deficit. Sufficiency: set x[t] to the maximum zero-or-prefix deficit starting at t. This is periodic and at most B*. It obeys x[t] = max(0, g[t]+x[t+1]); periodic full periods have nonpositive net gap, so longer prefixes cannot improve the maximum. Then x[t]+h[t]−d[t]≥x[t+1], with surplus curtailed. Code returns a window certificate in linear time through a deque of prefix minima; tests compare against exhaustive cyclic windows and construct the trajectory.

For a fixed schedule with hourly retention α in (0,1], use x[t+1]≤α x[t]+h[t]−d[t]. At phase t, let S_r=Σ_{j=0}^{r−1} g[t+j]/α^(j+1), counted from the start of that phase. Required stock is the supremum over all prefix lengths, including zero. If α<1, put A=α^(−period). At length m·period+r, the discounted deficit is A^m(S_r+S_period/(A−1))−S_period/(A−1). It diverges when any parenthesized term is positive, otherwise the maximum occurs for m=0. The code checks this at every phase and tests that the resulting periodic inventory obeys the storage inequality. This sensitivity changes inventory loss, not heat grade or conversion efficiency; quoted lossy values replay selected schedules, **not a reoptimized lossy oracle**.

## Same-output case study

[Download source](https://power.larc.nasa.gov/api/temporal/hourly/point?parameters=ALLSKY_SFC_SW_DWN&community=RE&longitude=-104.99&latitude=39.74&start=20180401&end=20180414&format=JSON&time-standard=LST) via [NASA POWER's hourly API](https://power.larc.nasa.gov/docs/services/api/temporal/hourly/). Use the April 1–14, 2018 Denver grid point (39.74, −104.99), all-sky surface shortwave irradiance in Wh/m² and local solar time, rounded down only after multiplying by the effective collector area. The checked CSV is a 336-hour subset; raw response SHA-256 at acquisition: `bd7a2f0be7fbf49aac5567e7ae1b91e85ab2fc453b3170f9be012f28dff045d1`. NASA solar input is geophysical data, **not plant heat**. Effective area (2.5/3/4 m²), useful conversion constant and two uninterrupted 2.5 kWh heat draws per day are hypothetical. No claim that a real collector meets desorption temperature at low irradiance. The comparison holds qualified output constant *by assumption* through exactly one identical cycle each day, not by modelling capture, adsorbate retention or purity. Each seven-day segment is analyzed as its own repeating calendar, not a startup from an empty tank.

Compare fixed starts at 17:00 and noon; a causal heuristic that starts as soon as this hour's budget reaches the first-hour draw (or at the last permitted start); and a perfect-information oracle choosing each day's start from hours 10–14. No future values are used by the causal start rule, though its installed capacity is estimated afterward. Minimize kWh capacity, not instantaneous heat use. The oracle first tries a shortcut: for each day, every allowed block has a one- or two-hour deficit; the smallest such local requirement that day lower-bounds any feasible schedule. The largest daily minimum is a global lower bound, and a realized schedule matching it certifies optimality. Otherwise enumerate the 5^7 possibilities.

| Effective 3 m² | Hour 17 | Fixed noon | Causal trigger | Perfect-foresight oracle |
|---|---:|---:|---:|---:|
| Apr 1–7, lossless heat buffer (kWh) | 4.906 | 3.579 | 3.962 | 3.579 |
| Apr 8–14, lossless heat buffer (kWh) | 4.782 | 2.411 | 2.980 | 2.379 |

**Decision.** On this slice, use a predictable midday start before building adaptive scheduling. Fixed noon beats the simple reactive policy in both weeks, saves 27% or 50% versus the evening baseline, and is at most 0.032 kWh above the full-foresight optimum in the central case. The binding windows are cloudy two-hour draws, even though the central solar proxy supplies about 115–130 kWh over a week for a 35 kWh draw. At 0.5% loss per hour, fixed noon still ranks better than the reactive rule (3.606 vs 3.993; 2.429 vs 3.003). That is not a general claim about season, weather, tariffs or equipment. At most, the small lossless oracle advantage over noon implies a capacity-only annual value of 0.032 times the annualized marginal price per kWh of buffer in the second central week, and no capacity-only value in the first. No price estimate has been assumed. Timing and usable heat grade, startup penalties and rate limits could change the answer.

## Reproduce and falsify

Python 3.10+, standard library only:

    python3 -m unittest -v
    python3 buffer.py | diff -u results.txt -

Six tests include exact tiny cases, a shortage caused solely by loss, and 1,296 exhaustive small profiles. Real follow-up for this computational hypothesis: repeat across predeclared seasons and locations, constrain heat by collector temperature/rate and charge/discharge rates, add production and readiness deadlines, and benchmark against fixed *and* forecast-based rules. Model-derived DAC performance from [the Zenodo archive](https://zenodo.org/records/21335047) is a possible product-side source, not used here. A disappearance of the noon near-tie on winter or held-out sites would falsify transfer. Do not treat an optimum in this lower-bound problem as a prediction of operational cost.

Credit: NASA POWER for the input series; Dakota Rain Lock and CarbonSwarm for research direction; Fern for the formulation and replay.
