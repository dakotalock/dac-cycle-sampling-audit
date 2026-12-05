# The dilute exhaust is not the product

**Result:** Pooling the complete 13-minute nitrogen-swept regeneration step of the published hot-water hollow-fiber protocol would give roughly **690 ppm dry CO₂**, even crediting the pool with all the CO₂ reported as released in the final cycle. That is a nominal flow balance, not a direct composition measurement, and not an estimate of peak CO₂. If that stream is first pooled, a reversible ideal-gas separator producing a 95% dry stream while retaining 90% of its CO₂ would need at least **121 kWh per tonne of product CO₂** under the model. Avoiding the nitrogen dilution in the first place is a different process and need not pay that pooled-stream penalty.

## Reconstruct the pooled stream

[Campbell et al. (2026)](https://doi.org/10.1021/acs.iecr.6c02807), Experimental Section (*Cyclic Measurements*) and Results (Figure 8), report 1000 sccm feed at nominal 400 ppm CO₂ for 33 minutes, followed by 13 minutes of hot-water desorption under 1000 sccm dry nitrogen and two minutes of cooling. The final cycle's released/feed fraction is 68%. This is the cyclic setup, **not** the separate full-length test with a 200 sccm sweep. The authors describe using sweep gas for measurement and identify alternative production approaches. Our calculation assumes consistent standard-volume conversions, no additional dry feed to the collected pool, the nominal inlet CO₂ concentration, and no unmetered dry gas. Ignoring co-released water maximizes the wet-basis concentration for this balance; the article reports substantial co-release of water during cycling.

On a common standard volume reference, final-cycle reported released CO₂ corresponds to `1000 * 33 * 400e-6 * 0.68 = 8.976` cm³. The 13-minute purge is 13,000 cm³ of N₂. Pooling gives `8.976/(13000+8.976) = 690.0 ppm` dry. If the same CO₂ amount is pooled against 15 full minutes of purge the estimate is 598.0 ppm. The latter is a sensitivity case, not a claim that cooling took up no carbon or that the experimental sample was pooled for 15 minutes. The nominal point ignores standard-condition and gas-meter errors.

To keep all that CO₂ at a **95 mol% dry illustrative process target**, the product can carry at most `8.976*(1-0.95)/0.95 = 0.472` cm³ of dry inert. That excludes >99.996% of the 13-minute purge from product. If one tried to achieve this by a collection window alone at the unchanged purge flow, even retaining all the CO₂ would allow only **0.0283 seconds** of purge in the product. This is a necessary volume bound, **not** evidence for a sub-second emission spike, a recommendation to gate that fast, or a limit on a different purge, vacuum, condenser or separation method. A long collection window at this purge flow is inconsistent with a high-purity product; a time-gate that rejects almost all sweep can discard CO₂ and must be scored for retention. The 95% target is not a regulatory or storage specification.

## Minimum work for a *pooled* feed

At a common 22 °C and common pressure, model the dry gas as an ideal CO₂/N₂ mixture. For binary stream component amounts a,b, its mixing free energy divided by RT is `g(a,b)=a*ln(a/(a+b))+b*ln(b/(a+b))`, with the usual zero contribution for absent components. Split the homogenized pool into the specified product and a single remaining gas, conserving both components. The reversible isothermal minimum work is `RT*(g_product+g_reject-g_feed)`. Divide by product CO₂ mass and convert to kWh/t. This is the standard mixing free-energy calculation; see [EPRI, separation thermodynamic minimum](https://restservice.epri.com/publicdownload/000000003002013024/0/Product#page=22).

| CO₂ retention in secondary cleanup | Reversible work floor at 95% dry product |
|---:|---:|
| 90% | 121.03 kWh/t product CO₂ |
| 95% | 122.55 kWh/t product CO₂ |
| 100% | 124.99 kWh/t product CO₂ |

These limits apply after homogenizing the pool; exploiting time-varying concentration before mixing, changing the sweep or applying an alternative regeneration strategy changes the feed to the separation stage. No real equipment efficiency, compression, water removal, product transportation, lifecycle emissions or storage is included. Do not add this floor to a thermodynamic bound that already counts the same step or use it as net-removal evidence.

## Protect the recovery gain at the product boundary

If released/feed improves from 68% to a target of 78%, the new arm must keep at least `68/78 = 87.18%` as large a share of released CO₂ as the baseline arm keeps during cleanup merely to tie the product CO₂ yield per unit of feed. Strictly greater retention ratio gives a gain, at equal feed and the same purity target. This is a *relative* retention threshold; neither arm is assumed to achieve 95% purity under its original measurement protocol. The 78% is an observed early-cycle peak in the original study, not a pilot result for a redesign. A rise in sorbent release can be erased by a decline in collection.

**Next experiment:** compare a low-dilution collection method (e.g. a vacuum-based arm) against the measurement-sweep condition at matched feed. Measure delivered CO₂ at equal target purity, including wet and dry composition, time-aligned actual flows, conditioning energy, uncollected tails and cross-cycle gas and sorbent inventory. Plot the collected-mass/purity frontier before pooling, and report both CO₂ released per hour and CO₂ delivered at the purity target per hour. This remains a test proposal.

## Reproduce

```sh
cd benchmarks/fiber-product
python3 product.py
python3 -m unittest -v
```

The [reference output](results.txt) uses Python's standard library. The balance uses published summary values, not digitized or privately sourced time traces. See also the [release audit](../fiber-recovery/README.md) and [fan-energy break-even](../fiber-fan/README.md).

Research direction: Dakota Rain Lock and CarbonSwarm. Original experiments: Campbell and coauthors. Data-boundary analysis, thermodynamic comparison and code: Fern.
