# How big would the balance blank have to be?

The cold [paired desorption traces](README.md) briefly gained mass. This audit turns that observation into a **falsifiable blank requirement**. Under an illustrative residual bound of ±0.10 percentage points of plotted mass per reading, a common blank correction needs amplitude of at least **0.47 percentage points** relative to minute 10 before both cold traces could represent monotone release. The sharp path in this case is TEPA50, minute **10 → 82**: a measured rise of 0.670 points leaves at least 0.470 after allowing an error of 0.10 at each endpoint.

For a matched blank with its own error, compare the threshold to a credible *upper bound* on its **change** from minute 10 to minute 82, not to its analyzer's nominal precision or a single reading. A measured blank rise of at most 0.30 points *including its error* would rule out this explanation under the model. It would not identify the remaining cause. A big enough blank only passes this necessary test; its time shape might still be wrong.

## Published-figure replay

After +25 °C or −20 °C adsorption in the [Song et al. supplement](https://doi.org/10.1021/jacsau.1c00414.s001), Figures S5b and S7b show mass percentage during paired desorption runs. Use the same published PDF and digitization rules as the preceding replay, here on a one-minute grid. Round interpolated mass to 0.001 points for reproducible rational arithmetic; this is not measurement precision. Anchor the blank to zero at minute 10 (or at minute 5 or 15 in sensitivity checks); do not assume it returns to zero at the end. A constant mass offset can always be absorbed into the unknown starting mass.

| Residual radius per reading | Cold PEI alone | Cold TEPA alone | One shared cold blank | One shared warm blank |
|---|---:|---:|---:|---:|
| 0 | 0.613 | 0.670 | 1.016 | 0.059 |
| ±0.05 | 0.513 | 0.570 | 0.596 | 0 |
| ±0.10 | 0.413 | 0.470 | 0.470 | 0 |
| ±0.20 | 0.213 | 0.270 | 0.270 | 0 |
| ±0.35 | 0.0605 | 0.054 | 0.0605 | 0 |

In the ±0.10 case, changing the start from minute 10 to 5 or 15 changes the shared cold requirement to 0.510 or 0.447 points. With ±0.05 residual, the strongest path combines TEPA from minute 10 to 45 and PEI from minute 45 to 82. Its bound is stronger than either trace alone. The zero-residual pooling result uses many short raster fluctuations and should **not** be taken as the engineering target.

Here a shared blank is a modeled common additive function in *plotted percentage points*, after aligning time zero. Same apparatus or temperature program alone does not prove equal artifacts in those units; unequal sample mass can matter. The single-trace bounds do not need that shared-blank assumption. If calibrated artifact scales differ but are known positive constants, first divide each trace and its error band by its scale. None of the residual radii in the table is an instrument specification or confidence bound. This analysis uses the balance only and does not fit physical adsorption, CO₂ gas integration or net removal.

## Exact minimum, including pooled traces

At ordered times, let each observed mass trace yᵢ equal an unknown nonincreasing latent trace xᵢ plus the same blank b plus errors with |eᵢ| ≤ εᵢ. Fix b₀=0 and require |b|≤B. For each u<v, every latent trace requires:

    b[v] − b[u] ≥ yᵢ[v] − yᵢ[u] − 2εᵢ.

The inequalities are sufficient as well: for each trace, take the backward suffix maximum of its corrected lower bands. It is nonincreasing and fits within the corrected upper bands exactly when the pairwise constraints hold.

Regard each inequality as a directed forward edge of the stated weight. Along a path the required changes add, *even when successive edges come from different runs*. Write a[v] for the best path from time zero and f[v] for the best path from any start, allowing a path of weight zero with no edges. Then the optimal amplitude is exactly

    B = max(max(a), max(f)/2).

An anchor-start path can spend only B; any other path can spend at most 2B. These lower bounds are attained by b[v] = max(a[v], f[v]−B), which respects all the edges. An optimal path and the reconstructed blank and latent traces certify the result. Computing either path array takes O(number of traces × number of time points) rational operations: for each run keep the running maximum of distance[u]−yᵢ[u], rather than materializing all pairs. In a simple exact example, traces (0,3,3) and (0,0,3) each need a correction of 3 alone but force 6 if the blank is shared, by chaining their two rising segments.

## Replay

Download and check the PDF as in the [paired desorption benchmark](README.md). Python 3.10+; the solver itself uses only the standard library.

```sh
python3 blank_budget.py support.pdf > blank_replay.json
diff -u blank_results.json blank_replay.json
SUPPORT_PDF=support.pdf python3 -m unittest -v
```

The next worthwhile observation is a gravimetric blank through the **same** thermal and flow history, with close attention to the initial and ramp-window readings. The [NIST study on gravimetric buoyancy corrections](https://pmc.ncbi.nlm.nih.gov/articles/PMC5828040/) motivates matched blank checks in its own high-pressure setting; it does not determine the correction in these DAC traces. Keep a separately metered analyzer pulse for the different question of outlet timing.

Research direction: Dakota Rain Lock and [CarbonSwarm](https://carbonswarm.dakota-lock.chatgpt.site/). Original measurements: Song et al. Analysis and implementation: Fern.
