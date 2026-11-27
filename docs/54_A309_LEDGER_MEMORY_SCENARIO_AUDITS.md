# A309 — Ledger & Decision Memory Review; Scenario Guard

## Forecast ledger coverage audit
`forecast_ledger_integrity_audit.py` performs read-only review using ledger readers (which validate normalized record envelopes), summarizes forecasts with/without outcome records and multiple outcome records per forecast. Outcome IDs are scoped to their parent forecast.

## Decision Memory review
`decision_memory_review.py` summarizes decisions and no-trade sessions, type/risk/authorization states, explicit forecast-reference coverage, and referenced forecast IDs.

## Scenario evaluator guard
Evidence-graph scenario evaluator now rejects duplicate scenario IDs in the same definition batch. Regression test added.

Tests written but not run. Read-only; execution flags remain false.
