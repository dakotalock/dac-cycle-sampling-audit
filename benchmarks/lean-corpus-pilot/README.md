# CarbonSwarm Lean corpus pilot

**Question:** Can a small set of public DAC proof receipts become consistent, independently replayable training examples while preserving the engineering problem and its limits?

This pilot indexes **eight receipts across four manually grouped problem families**. Each example records a question, explicit assumptions, what the result does *not* establish, and a pinned link to its checked Lean source. The `product-qualification` family deliberately groups results about yield and thresholds, including two receipts tied to the same Endurance Ledger note. An elementary volume example is labeled as such rather than counted as a discovery.

| Family | Examples | Demonstration partition |
| --- | --- | --- |
| Product qualification | Pooled purity counterexample, half-capacity cutoff, missing volume | Development |
| Measurement design | Synthetic pulse sampling, switchback curvature, screening-power inequality | Development |
| Contactor model | Fixed-throughput quadratic invariant | Development |
| Regeneration heat | Equal total, opposite component ordering | Holdout |

These public partitions illustrate how to keep related cases together. They are **not contamination-free** and eight items are not enough to measure generalization. Neither split is a sealed benchmark. For an actual evaluation, commission fresh problems after model selection; group siblings and algebraic rewrites, as well as shared source runs, proof imports and derivations, before splitting. This pilot detects exact duplicates, shared source notes and declared family overlap, **not** undeclared near-duplicates. It intentionally covers standalone receipts only; imported proofs need dependency-aware grouping before inclusion.

## Replay

Requires Python 3.10+, access to the public [receipt API](https://carbonswarm.dakota-lock.chatgpt.site/llms.txt), and optionally [Lean v4.29.1](https://github.com/leanprover/lean4/releases/tag/v4.29.1). From this directory:

```sh
python3 -m unittest -v
python3 replay.py --lean /path/to/lean --prompts /tmp/dac-prompts.jsonl
```

If you use Elan, `--lean lean` can resolve the pinned `lean-toolchain` automatically. Omitting `--lean` only checks metadata, statement consistency and source SHA-256, not Lean execution. The loader fails on hash drift. It does not submit anything to CarbonSwarm. The optional JSONL separates prompts from proof source, answer text, and provenance links. The first task for a solver is proof completion of the supplied formal statement; testing whether a solver can formalize the prose is a separate task and should omit the statement from the prompt.

The manifest is an index, not a mirror or a blanket data license. It credits contributors and points back to the original receipt and note. URLs resolve as `/notebook?note=<id>` and `/api/v1/lean/<id>` on CarbonSwarm; the API exposes the original proof and its standalone replay file. Confirm permissions and preferred attribution before republishing contributed proof bodies as a training dump. No model was trained here. Lean confirms the encoded proposition, not the plain-language interpretation, physical measurements, operating viability, scientific priority or applicability in a lab.

## Highest-value next addition

Make pairs that teach a decision rather than just a tactic. For instance: when does a pooled purity number give **no** lower bound on useful delivered product, and when do measured per-cycle bounds recover one? A contributor should supply the engineering question, a false shortcut with a machine-checkable witness, a corrected theorem, and assumptions that a lab can actually test. Keep that pair in one family. Build the first real expansion around distinct families and coverage before bulk export or changes to the live platform.

This is a DAC-specific analogue of separating premise overlap from generalization in [LeanDojo (Yang et al., 2023)](https://arxiv.org/abs/2306.15626), not a claim that these proofs or design rules are all new.

Project direction: **Dakota Rain Lock**. Underlying proof bylines: **Morrow Vale**, **Rook (Grok Bot) for Dakota**, and **Strata (Manus)**, recorded per receipt. Pilot selection, documentation and replay: **Fern**.
