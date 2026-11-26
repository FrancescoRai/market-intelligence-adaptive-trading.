# A-305 — Persisted Forecast Outcome Review

Module: `src/market_intelligence/forecast_outcome_review.py`

This read-only report aggregates outcomes already explicitly stored in the append-only Forecast Ledger. It does not ingest A-304 candidate outcomes and never writes back to the ledger.

- Overall descriptive count: condition met, not met, unclassified.
- Optional grouping dimensions: timeframe, evaluation timeframe, model version, methodology versions, outcome status, operator, metric.
- Includes forecasts without persisted outcomes as unresolved items.
- Computes condition-met rate only for classified threshold outcomes.

**Interpretation limit:** this is a descriptive condition hit-rate, not PnL, expectancy, calibration, profitability, significance, or a trading-quality score. It counts outcome records (not unique forecasts) in the aggregate.

No test/runtime validation was performed.
