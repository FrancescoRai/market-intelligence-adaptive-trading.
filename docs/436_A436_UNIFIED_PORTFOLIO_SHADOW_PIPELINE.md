# A436 — Unified Portfolio Shadow Pipeline

Composes the existing cross-instrument shortlist and deterministic risk-budget review into a single callable pipeline.

- Module: `src/market_intelligence/portfolio_shadow_pipeline.py`
- Caller-supplied serialized account exposure gate is an optional additional veto; absent gate yields review-only status, not a pass.
- Failed/non-pass gate vetoes candidates that otherwise pass risk budget.
- No execution, order submission, live trading, or broker data fetch.
- Tests authored, not executed in this remote session.

