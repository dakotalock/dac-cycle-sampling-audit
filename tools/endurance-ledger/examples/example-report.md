# DAC endurance ledger

**SYNTHETIC EXAMPLE — not measured.**

Cartridge: Small numerical fixture — not an actual cartridge. Operator state: retired. Recorded executed cycles: 5.
Yield target: 2 qualified mol CO₂ per initial dry kg.

| Question | Recorded-prefix bounds, mol/kg | Lifetime bounds, mol/kg | Decision |
|---|---:|---:|---|
| What did the cartridge actually deliver? | [2.401, 3.235] | [2.401, 3.235] | MEETS YIELD GATE |
| What could it deliver before the declared capacity cutoff? | [1.588, 2.827] | [1.588, 2.827] | UNRESOLVED |

Earliest possible cutoff is before cycle 3. Latest forced cutoff is before cycle 5.
Missing qualified product measurements: [4]. Missing pre-cycle capacity: none.
If no cycle forces the policy cutoff, the policy lifetime upper bound remains open, even if the operator retired the cartridge for another reason.
Passing this cumulative yield target does not certify net removal, durability beyond the evidence, or a price.

## Replay
- retirement_reason: Synthetic end-of-run decision after five cycles
- missing_product_cap_basis: Toy hard upper bound for the unmeasured fourth cycle
- Manifest SHA-256: `e98464de72a82546fa05d7da847c4f6fd37ba49ddace718a70ee3a43260c2378`.
- CSV SHA-256: `2a0dad20f5d24cf924bb5088417dc3bf32521081a0d32128ea4e3adacf5bbe24`.
