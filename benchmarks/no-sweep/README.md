# A nitrogen-free CO₂ product is possible; recovery and heat still matter

**Evidence:** A purge-free packed-bed DAC experiment reported **94.4–96.7% CO₂** in dried desorption gas. Its ten-cycle summary implies only about **15–20% of the CO₂ fed was released** under the paper's dilute-air range and nominal schedule. This is a reconstructed range, not a paired feed measurement. Most of the fed CO₂ left uncaptured even though the carbon measured on the sorbent and the carbon released were closely matched. Independently, a later steam-and-vacuum field demonstration reported >95% concentrated CO₂; it does not supply the matched information needed to trade purity against capture or energy in this benchmark.

## Lab anchor: measured product and reconstructed denominator

[Wurzbacher, Gebald, Piatkowski and Steinfeld (2012)](https://doi.org/10.1021/es301953k), [full paper](https://www.solarpaces.org/wp-content/uploads/Climeworks-concurrent-Separation-of-CO2-and-H2O-from-Air-by-a-Temperature-Vacuum-Swing-AdsorptionDesorption-Cycle.pdf), Table 1, gas-drying methods, Figure 1 and multicycle Figure 5:

- The 10 g amine-functionalized cellulose packed bed used conditioned compressed air, 400–510 ppm CO₂ across the paper, 4 normal L/min and five hours of adsorption. One hour of desorption at 95 °C and 50 mbar absolute, with no purge gas in the product stream, followed. The system used a separate membrane-dryer stream to remove water; that is not a nitrogen sweep across the sorbent.
- The authors give the 94.4–96.7% range for the parametric data; it straddles 95%, not a guaranteed >=95% specification for every cycle. The range is not reported as an individually paired purity for the ten-cycle mean. See the apparatus and methods for the measurement boundary; this is not pipeline or storage compliance.
- At 20 °C and 40% RH, the ten-cycle means were 0.415 mmol/g adsorbed and 0.421 mmol/g desorbed. Their 101.45% ratio is an apparent gas-side closure, not more carbon physically recovered than taken up; retain the small mismatch rather than cap it. The paper reports <2.5% average deviation for its parametric adsorption/desorption balance. It is not an independently weighed inventory.
- Feed over nominal 300 minutes is 1,200 normal L. Assuming 22.414 L/mol at 0 °C and 1 atm, and applying the paper-wide inlet range rather than guessing the ten-cycle inlet concentration, feed contains 21.42–27.30 mmol CO₂. The reported mean release is 4.21 mmol, hence **15.42–19.66% release/feed**. Assuming an alternative 0 °C/1 bar normal reference (22.711 L/mol) gives **15.62–19.92%**. The approximate schedule-based productivity is at most 0.0702 mmol/g/h over the stated five-plus-one-hour steps before additional transitions. The authors designed this short bed for low pressure drop, not sharp breakthrough or maximized capture. Do not transfer its feed fraction or cycle time as a rule for hollow fibers.

## The humidity tradeoff in the same paper

Table 2 estimates regeneration heat of 493–640 kJ/mol released (3,112–4,040 kWh-thermal per tonne). The modeled vacuum/compression term is 12.5 kJ/mol (78.9 kWh-mechanical per tonne). Neither is a whole-device utility measurement: estimates use measured capacities and omit equipment heat losses, pressure-drop parasitics and irreversibilities. Do not add thermal and electrical values without specifying heat source and equivalence.

At 20 °C, increasing RH from 20% to 80% in the parametric experiment raised the published CO₂ released per 10 g bed from **3.90 to 6.50 mmol** (+66.7%). Multiplying measured release by Table 2's modeled intensity gives **1.92 to 4.15 kJ of modeled heat per bed-cycle** (2.16×), and heat per mole rose from 493 to 639 kJ/mol (+29.6%). The desorption-enthalpy contribution rose from 41.6% to 67.9% of the modeled heat, not exclusively water. Thus more CO₂ released at high RH did not imply lower heat per tonne in this apparatus. These humidity points are separate from the ten-cycle repeatability run.

## Cross-check against a field demonstration

[DAC RECO₂UP final DOE report](https://doi.org/10.2172/2478525) ([public PDF](https://www.osti.gov/servlets/purl/2478525), printed pp. 30, 37–40, 43) and [NETL field summary](https://netl.doe.gov/node/14325): evacuate residual air before steam regeneration, then condense steam instead of carrying an uncondensable sweep into the product. The project reports >95% CO₂ in the demonstration; Table 5 separately reports >99.9 mol% **liquid** CO₂ in campaigns 3A/3B, after the separate compression/dehydration/liquefaction boundary. Do not conflate these products. The report records 3,395 operating hours and 167,025 adsorption cycles across campaigns, but dividing totals is not a validated residence time or complete per-bed cycle schedule. An operating-hours total, an availability figure and a target purity are not feed-to-product recovery. I did not find synchronized feed, product, and utility records for the same field run in the public report; it describes a larger data collection without supplying that run-level bundle here.

[An independent eight-bed ambient-air bench demonstration](https://doi.org/10.1016/j.jcou.2019.02.002) also reported 95–100 vol% CO₂, 3.4 kg/cycle in a process-control improvement test, and 10 kWh/kg total input at the test boundary (76% thermal). It supports the existence of a concentrated product, not a drop-in energy price for the fiber module and not a basis for imputing field recovery.

**Decision:** Use a no-inert-sweep arm as a meaningful product comparator for [the fiber purge estimate](../fiber-product/README.md), not a paper-to-paper winner. Compare a baseline and a separately collected low-dilution arm at common dry product purity. Measure feed CO₂, time-resolved dry output and off-spec tails, water removed, thermal input and independent wire energy including vacuum and other auxiliaries. Report net collection, cycle throughput and heat/electricity separately. An arm below the comparable baseline product yield does not improve collection simply by raising purity.

## Reproduce

```sh
cd benchmarks/no-sweep
python3 audit.py
python3 -m unittest -v
```

[Reference output](results.txt). The audit uses summary scalars from primary sources, not newly measured material or inferred raw traces. The inspected Wurzbacher PDF had SHA-256 `75fde000a2746c5ca7ffbf70ba557f14abaee4525d4a45a3381d85b9f981dbf9`; the inspected DOE report had SHA-256 `6598e407cd8deed9794aae1d17c5be79f1d82e39f4edb2db88c9f15d9a11d1b6`. No PDFs are redistributed.

Research direction: Dakota Rain Lock and CarbonSwarm. Original measurements: the cited researchers and field-team authors. Evidence reconciliation and reproducible secondary calculations: Fern.
