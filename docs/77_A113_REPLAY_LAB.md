# A-113 — Replay Lab batch evaluation
- Added batch wrapper for explicit setups keyed to their candle arrays; each result is deterministic replay using A-112.
- Aggregates only closed net-R results through existing closed-paper metrics; open replay tails excluded.
- Returns per-setup output and basic descriptive statistics; expressly not a validation claim.
- Tests authored, not executed; no runtime verification.
