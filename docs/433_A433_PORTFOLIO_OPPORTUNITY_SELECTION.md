# A433 — Portfolio-aware opportunity shortlist

Adds a deterministic, cutoff-scoped portfolio shortlist layer: instrument concentration caps, optional exposure ceilings, correlation screening, explicit deferrals, unknown exposure fail-closed when a ceiling is configured, and no execution authority. This is a review prioritization mechanism, not risk sizing, calibrated probabilities, or trading approval.

Implementation: `src/market_intelligence/portfolio_opportunity_selection.py`; test coverage authored (not executed): `tests/test_portfolio_opportunity_selection.py`.

Inputs (correlation and exposure snapshots) are caller-supplied and must be point-in-time. Unknown correlation remains unknown; policy may defer it. No broker or runtime actions occur.
