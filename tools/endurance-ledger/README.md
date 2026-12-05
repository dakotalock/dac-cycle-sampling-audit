# DAC Endurance Ledger

This local tool answers two different questions for one replaceable cartridge: **how much on-spec dry CO₂ did it actually deliver, and how much would be credited before a declared capacity-based replacement rule?** The latter must not count cycles after a cutoff simply because the lab kept running to characterize the material. It pairs with the [bench comparator](../bench-compare/) and the [2,000-cycle PEI study](../../benchmarks/pei-lifetime-gate/). No model for future wear is fitted. No data are uploaded.

## Quick start

Python 3.10+, no third-party dependencies. In this directory:

    python3 ledger.py examples/cartridge.json
    python3 ledger.py examples/cartridge.json --format json
    python3 -m unittest -v

The [included report](examples/example-report.md) is synthetic. With one missing product reading and an uncertain cutoff, the actual run delivered at least 2.401 mol/kg by the rounded report, yet the declared policy yields **1.588–2.827 mol/kg** (outward-rounded) against a toy target of 2. The lab ran five cycles; a rule-based replacement could have stopped it before cycle 3 and must have stopped it before cycle 5 under the fixture bounds. This demonstrates why qualifying the history actually executed is not the same as qualifying a replacement policy.

## Export one cartridge

Copy [the manifest](examples/cartridge.json) and [cycle table](examples/cycles.csv). Set the **predeclared** yield threshold in mol/kg from the chosen economic scenario; don't insert $/t into this field. Document prices, energy and emissions assumptions separately, as in the PEI benchmark. Provide a strictly positive interval for the initial dry mass of **one** replaceable sorbent charge, using the same active-material/support basis as the model's price. No top-ups, summed replicates or blended cartridges. Use a separate file for each independent replicate.

| CSV column | Meaning |
|---|---|
| `cycle`, `kind` | Consecutive 1-based integers and `run` if actually executed. An optional final `checkpoint` means a capacity measurement before a cycle that was not executed. No output is assigned to this row. |
| `pre_capacity_mol_lo`, `pre_capacity_mol_hi` | Bounds on calibrated working capacity in absolute mol for this cartridge, known or independently bounded **before** the cycle. The first row supplies the strictly positive reference capacity for the cutoff. A capacity calculated only after running cannot retroactively act as a pre-run stop signal. Do not infer it from nominal sorbent specs. |
| `qualified_mol_lo`, `qualified_mol_hi` | Bounds on dry CO₂ actually delivered at the product boundary **and meeting the product spec**, not mol adsorbed, total flow, or gross desorption. Use measured flow/purity and timing or a validated collection method. The bench comparator can bound qualified mass in one defined block; convert its measured kg to mol on the same basis, or integrate per-cycle records directly. |

Use finite nonnegative decimals. The bounds should be simultaneous hard bounds over the run (not unadjusted per-cycle 95% intervals); the tool cannot validate calibration, carryover, or completeness. To report a missing measurement leave **both** endpoints blank, and retain the cycle row. Zero-to-unknown is not zero; missing product has no upper bound unless the operator supplies a defensible per-missing-cycle cap and its basis. Missing pre-capacity can allow an earlier cutoff but cannot force one. Missing whole cycle rows and half-entered bounds reject the report. Include the reference measurement even if some later readings are missing.

For actual data use `evidence: "lab"` and name the `formulation`, `mass_basis`, `product_spec`, `uncertainty_basis`, and `economic_gate_basis` in the manifest. Set `state: "retired"` with a reason only if the recorded charge was actually retired; this does not assert that the declared capacity-based policy was followed. For an ongoing test, leave the lifetime upper bound open even if the measured prefix upper bound is finite.

## Why the bounds work

Let q₁ be initial capacity, r in (0,1) the cutoff fraction, and stop before the first cycle whose qᵢ ≤ rq₁. The first row cannot stop itself, because the reference is the **same** variable, not an independent sample. Choose q₁ at its upper bound and each later qᵢ at its lower bound to attain the earliest possible stop. Choose q₁ at its lower bound and every later qᵢ at its upper bound to attain the latest forced stop if it happens in the record. These are coherent reference choices, not a new reference chosen at each cycle. Nonnegative product means the earliest prefix gives the lower cumulative bound and the latest prefix gives the upper bound. Divide once by the common positive initial mass interval. This is sharp over the declared independent boxes, when endpoints needed for the construction are finite. Shared additional restrictions, such as an independently verified mass-capacity relationship, can make the result conservative; there is no independence claim about the physical process and no statistical confidence level in this arithmetic.

Check for a threshold at an end-of-run capacity checkpoint too, without counting imaginary production. If the policy cutoff is not forced by the recorded data, finite **recorded-prefix** upper yield does not imply a lifetime upper yield. Even after actual retirement the counterfactual policy may remain unresolved. A cumulative lower bound above the stated target can justify advancing to further validation without forecasting a curve. A finite upper bound below the target can rule out that run or policy under the stated accounting. Neither entails viability, sorbent field life, net removal, or a cost guarantee.

The Markdown report rounds intervals outward; JSON gives exact rationals and uses null for a missing finite upper bound. SHA-256 hashes pin the two inputs. For field work, retain the raw gas/heat/utility logs, cartridge mass calibration, actual oxygen and humidity history and cycle timestamps separately. The tool operates on summarized per-cycle intervals, not raw PLC logs or instantaneous instrument readings.

Credit: Dakota Rain Lock and CarbonSwarm, Rook’s Batch 33 problem framing, Fern’s bounded-interval tool and synthetic verification. No claim of literature priority or experimental confirmation.
