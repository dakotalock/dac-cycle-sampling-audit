# Purge-free capture needs an air budget, not just a vacuum setpoint

**Decision:** Measure trapped gas and air ingress before interpreting a low-dilution fiber comparison. On the scale of the [prior fiber balance](../fiber-product/README.md), an illustrative 95% dry product retaining 90% of the reported release can include only **0.425 standard cm³ of non-CO₂ gas per cycle**. A 10 mL effective void at 50 mbar dry-air partial pressure and 25 °C would already exceed that budget if all its gas reached the receiver, even without a leak. This is a conditional design screen, not a measurement of Campbell's fiber module or a storage specification.

## Basis and falsifiable boundary

[Campbell et al.](https://doi.org/10.1021/acs.iecr.6c02807) report a nominal final cycle with 68% release/feed after feeding 1000 sccm of nominal 400 ppm CO₂ for 33 minutes. Its nominal 8.976 standard cm³ of released CO₂ comes from the nitrogen-sweep experiment; it is not known how much the purge-free arm would release. We assume a **hypothetical 90%** of that amount reaches product, 8.0784 standard cm³. Values use a common reference of 0 °C and 1013.25 mbar for gas volumes; convert source flows to a common basis if their conventions differ. Added air is treated as entirely non-CO₂, a conservative trace-level approximation for atmospheric air. Water is excluded by the dry purity definition, not by assumption that the apparatus releases none.

For collected CO₂ C and target dry mole fraction y, the maximum non-CO₂ volume I is C(1-y)/y. If an effective void of V mL contains uniform dry-air partial pressure P at temperature T, its air inventory at standard conditions is V(P/Pstd)(Tstd/T). The stress assumes all that inventory reaches product. The receipt-level accounting is

```
A_trapped_into_product + integral(leak_into_product) + A_other <= C(1-y)/y
```

A_other includes valve pockets, gas released by materials, equipment holdup changes or other non-CO₂ carried into product that is not already counted. The illustrative grid sets A_other to zero, uses 298.15 K, and spreads the collectible leak allowance over a 13-minute window. It does not assume that actual leakage is constant. Gauge total pressure is not the same as dry-air partial pressure after heating or steam admission; account for all interconnected volumes and valve states, not just the free column volume. Negative headroom means that the stated residual alone rules out this scenario, not a negative leak.

| Illustrative effective void | Dry-air partial pressure | Standard trapped air | Maximum mean collectible leak |
|---:|---:|---:|---:|
| 5 mL | 50 mbar | 0.2260 cm³ | 0.01532 sccm |
| 10 mL | 25 mbar | 0.2260 cm³ | 0.01532 sccm |
| 10 mL | 50 mbar | 0.4521 cm³ | none, even with zero leakage |
| 20 mL | 10 mbar | 0.1808 cm³ | 0.01880 sccm |

A residual fraction deliberately vented before product collection would free air budget, but any CO₂ diverted with it reduces the numerator. That is why a deeper evacuation or longer discard is not automatically better.

## Pilot-scale transfer check: small residual can consume a large budget

[Schellevis and Brilman (2024)](https://doi.org/10.1039/D3RE00460K), [author institution PDF](https://research.utwente.nl/files/353224663/d3re00460k.pdf), subsection *Desorption section*: their kg-scale steam/vacuum unit reported **50–55% CO₂** in its product tank, with the balance described as air. They attributed most air to ingress during desorption and estimated residual air left after evacuation at approximately **2% of the existing total product stream**. That 2% is not 2% of the contaminants, nor is it the residual fraction after an upgrade.

At fixed delivered CO₂, normalize it to 1 mol. At existing purity p, total air per mol CO₂ is (1-p)/p and residual air per mol CO₂ is 0.02/p. A 95% target permits 0.05263 mol air per mol CO₂. Hence reaching 95% from 50–55% requires removing **93.6–94.7% of all air** on that normalization. If the estimated residual stays unchanged, it occupies **69–76%** of the new air budget, so ingress must fall by **97.9–98.7%**. Approximate source values feed this arithmetic; it is not a diagnosis independently identifying leak paths or a prediction of retrofit performance. The same conclusion does not follow from the 2% alone without matching the denominator and holding CO₂ fixed.

## Next measurement

Use an inert, geometry- and pressure-matched blank following the same valve/temperature sequence, with collection-side dry-gas amount and composition checked independently. Qualify the effective trapped volume by pressure/volume metrology and distinguish trapped initial air from ingress during the collection window (e.g. measure the hot blank over more than one window duration without changing valve states). Then check the blank's applicability on loaded cycles using the actual dry product balance, vented CO₂ and pressure/composition traces. Establish upper bounds on contaminant terms and a lower bound on delivered CO₂; compare the resulting purity lower bound to the prespecified target. Also track absolute product yield and power so a purity improvement that discards most product does not count as success. Do not mistake the blank or this model for an actual pressure rating or vacuum operating procedure.

## Reproduce

```sh
cd benchmarks/fiber-air-budget
python3 air.py
python3 -m unittest -v
```

[Reference output](results.txt); Python standard library. No transcribed time series or experimental uncertainty estimates. Research direction: Dakota Rain Lock and CarbonSwarm. Original measurements: Campbell et al. and Schellevis and Brilman. Budget, normalization and tests: Fern.
