# A305 — Forecast Review & Scenario Lifecycle Rollups

Date: 2026-11-27

## Forecast review
The persisted forecast outcome review now exposes:
- total outcome records;
- unique forecasts represented when record context is present;
- top-level count of unique forecasts with outcomes;
- breakdown of outcome statuses;
- descriptive condition-rate denominator and unclassified count.

## Interpretation safeguards
- Outcome records are not necessarily one-to-one with forecasts.
- Condition-hit rate is not PnL, expectancy, risk-adjusted return, probability calibration, or causal skill.
- Unresolved forecasts remain explicit.
- Review consumes only persisted outcomes, not evaluator candidates.

## Scenario lifecycle projection
Schema 0.3.0 exposes explicit rollup counts for active/watch, expired unresolved, invalidated, data-insufficient and not-yet-observed scenarios. These are operational states, not performance classifications.

## Validation
Regression coverage authored for aggregation denominators and lifecycle rollups. Tests have not been run in the current environment.

## Commits
- Forecast review: d5505d2fbc2f505ca82e2d378a01473c2f34f225
- Aggregation regression: 581274b9e5e101ea2d281cb988ad014cb607165b
- Lifecycle projection: 6e2d88643c79aed8a6cc85acff0ea7afef381727
- Lifecycle regression: 77595598494edcec01e15f226910af33d8316a5e
- Register: 18dc476b91b65a41e1ed7b162af4eb8e341d9c62

## Defensive status normalization
Missing outcome_status is grouped as UNSPECIFIED instead of failing sort/count aggregation. Regression test authored (not run).
- source commit: 1ec1f37a1b6b084b6e86a22afca02669090a7899
- test commit: b411ea5e029d69543cd1d1c1e627dad60a4526f3
