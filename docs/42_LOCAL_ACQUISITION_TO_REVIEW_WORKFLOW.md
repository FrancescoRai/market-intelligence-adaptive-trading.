# A-294 to A-296 — Local Acquisition-to-Review Workflow

## A-294 — Explicit MT5 read-only acquisition workflow
`local_readonly_review_workflow.py` is an explicit function (nothing executes on import). It connects to the user's configured MT5 terminal, reads closed OHLC bars for selected timeframes, persists bars through the existing Parquet helper, closes the terminal connection, then builds context and scenario snapshots.

## A-295 — Review bridge
`context_review_bridge.py` connects context/scenario artifacts to the existing unified review API. It submits no decision or forecast records, and operational-integrity inputs are deliberately empty, so the review remains incomplete/blocked or unknown rather than falsely passing. Report hashes are recomputed after bridge metadata is added.

## A-296 — Connected local workflow
The read-only workflow now returns context/scenario snapshot references and unified review status/blockers. Default timeframe set: M15/H1/H4/D1; configurable.

## Invoke locally (after installation)
Use a Python console:
```python
from market_intelligence.local_readonly_review_workflow import run_local_readonly_market_review
report = run_local_readonly_market_review(symbol="EURUSD")
print(report)
```
This is an explicit user invocation and makes a terminal data connection. No order submission methods are used.

## Safety and limitations
- No trading, order submission, strategy execution or account mutation.
- MT5 closed-bar data only, selected symbol/timeframes; no external macro/news/positioning/sentiment sources yet.
- Review bridge intentionally has no decisions or forecasts; expected readiness is blocked/incomplete.
- Runtime execution and tests remain unverified and must be performed on the user's PC.
