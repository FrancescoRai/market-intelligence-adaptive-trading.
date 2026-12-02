# Multi-Instrument Operational Review
Compiles one integrated operational review per instrument at a shared,
timezone-aware information cutoff. Outputs deterministic instrument ordering,
per-symbol postures, blocker/warning counts, order-book counts and prioritized
operator actions. Duplicate instruments and malformed inputs are rejected.
An optional shared portfolio context is passed through but never treated as a
calculated cross-asset exposure measure. The aggregator never submits orders,
connects to brokers or enables live trading. Model invocation is opt-in.

## Batch CLI
`python -m src.market_intelligence.multi_instrument_review_cli batch.json --output batch-report.json`
Input JSON contains a common `as_of` and a `cycles` array. Use
`--invoke-model --model <name>` only for deliberate local-model analysis.
The model adapter accepts loopback HTTP endpoints only.
