# A314–A315 — Retrospective skill review & counterfactual methodology journal

Two additive primitives implement the learning-context concept without pretending a local LLM is fine-tuned.

- `forecast_skill_review.py`: groups already evaluated forecast records by methodology/timeframe (or requested keys), excludes evaluations later than cutoff and malformed/unknown outcomes, exposes counts and a descriptive decisive outcome rate only when there are decisive records.
- `counterfactual_methodology_review.py`: validates an explicitly closed no-trade/alternative-methodology review, requires timezone-aware timestamps and cutoff <= evaluation end <= review as-of, and preserves observation/limitations and methodology outcome labels.
- Retrospective records are descriptive and evidence-based. They do not infer causality, alter methodology rules, tune parameters, or authorize execution.

## Intended next integration
Populate journals from frozen Forecast Ledger evaluations and closed no-trade sessions, linking episode/session IDs, evidence IDs and data lineage. For each missed opportunity, compare CRT/Wyckoff/PA/SMC hypotheses only when their rule cards and data requirements are frozen; missing data => NOT_TESTABLE. Keep the original forecast immutable.

The repository regression suite covers future-evaluation exclusion, empty denominators, closed cutoffs and completed retrospective sessions. The NO-TRADE episode journal now adds hash-chain verification, as-of reconstruction and CLI access; this is still retrospective record keeping, not learned strategy performance.
