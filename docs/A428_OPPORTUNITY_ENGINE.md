# A428 — Integrated Opportunity Assessment Engine

Implemented a causal, deterministic opportunity assessment layer over the existing conditional scenario bundle and optional market evidence, forecasts, thesis, lifecycle and risk context.

- Emits frozen opportunity envelopes with source snapshots, bounded descriptive score and transparent component decomposition.
- Separates score from probability/expected return (both remain null).
- Cutoff rejects future-dated source bundles; individual evidence/timeframe observations are only consumed through supplied causal upstream snapshots.
- Fail-closed blockers for missing identity, reviewable candidate status, trigger/invalidation, lifecycle and explicit risk block.
- Conflict penalties, classification and risk-review shortlist; no order/live execution authority.
- Tests authored but deliberately not executed during remote development.

Limitations: initial heuristics are not calibrated and have no demonstrated predictive edge. Risk context is only an optional upstream status contract; no sizing or risk approval is produced.
