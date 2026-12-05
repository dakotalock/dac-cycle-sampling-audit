# DAC bench comparison

**SYNTHETIC DEMO. No measured lab result.**

Rig: Illustrative TVS bench fixture only  
Boundary: Dry product at collection inlet; fan, vacuum, other electric and externally supplied regeneration heat during each full block  
Change: 8-minute example block versus 10-minute baseline; illustrative shortened regeneration  
Purity target: 95 mol%; throughput floor: 100.0% of baseline.

## ADVANCE CANDIDATE

- Qualified throughput clears the floor; neither utility per kg worsens and at least one strictly improves under the stated bounds. Replicate before changing the process.

| Metric | Baseline | Candidate |
|---|---:|---:|
| CO₂ arriving at product measurement boundary (kg) | [0.001858321, 0.001903796] | [0.001545105, 0.001583355] |
| Qualifying dry CO₂ (kg) | [0.001858321, 0.001903796] | [0.001545105, 0.001583355] |
| Qualified throughput (kg/hour) | [0.011149926, 0.011422773] | [0.011588293, 0.011875160] |
| Electricity, block total (kWhₑ) | [0.002150000, 0.002290000] | [0.001330000, 0.001430000] |
| Heat, block total (kWhₜₕ) | [0.008900000, 0.009100000] | [0.005000000, 0.005200000] |
| Electricity / qualified CO₂ (kWhₑ/kg) | [1.129323059, 1.232295148] | [0.839988740, 0.925502929] |
| Heat / qualified CO₂ (kWhₜₕ/kg) | [4.674872200, 4.896893383] | [3.157852409, 3.365465194] |
| Energy-only cost (USD/kg) | [0.322513655, 0.343751154] | [0.227112745, 0.245678960] |
| Purity-crossing bins (uncertain) | 0 | 0 |

One pair supports only a conditional run comparison. This report does not certify a causal improvement, sorbent lifetime, net removal or full capture cost.

## Replay
Comparator 1.0. Manifest SHA-256: `f87521ba64b21df17d262f25842ff4f7bb1d6eb335e00cf7d1d5ac050e8fa273`.
- Baseline (baseline): 2026-01-01T00:00:00+00:00 to 2026-01-01T00:10:00+00:00
  - `baseline-gas.csv`: `d73ec338e8d5dc472ced42c744f6d06fb611821512d11f1b9f573d861d6bccea`
  - `baseline-utility.csv`: `7b74b35003ae93efc0176d356f4c3c3aade754de5eb5164dbe88525319faa102`
- Candidate (shorter heating): 2026-01-01T02:00:00+00:00 to 2026-01-01T02:08:00+00:00
  - `candidate-gas.csv`: `90ea03cd3220558f364fbe46f06cb49bcd6ef0911c15390c8227af714db1a861`
  - `candidate-utility.csv`: `de76804ca22fc499a7421d588e9068033ac1b86a064fcda295de4f7964759eb2`
