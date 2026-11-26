# Forecast resolution coverage and cohort metrics

## Purpose
Forecast Error Analysis v0.3.0 adds an explicit resolution-coverage summary and transparent descriptive classification. This is intended to prevent a misleading success-share calculation when unresolved forecasts are silently omitted.

## Classification
- `CONFIRMED` and `CONDITION_MET`: descriptive success.
- `INVALIDATED` and `CONDITION_NOT_MET`: descriptive failure.
- `MIXED`, `INDETERMINATE`, `EXPIRED`, and missing outcomes: unresolved.

These labels are strictly evaluation-status labels under the forecast's frozen rule. They do **not** represent profitability, tradability, expected value, or statistical significance.

## Metrics
- resolved count: success + failure labels
- unresolved count: ambiguous, expired, or missing outcome
- resolution coverage: resolved / selected forecasts
- success share of resolved: successes / resolved

Both rates are nullable when their denominator is zero. The cohort inventory groups explicit forecast-time instrument, timeframe, model version, methodology version and context labels; it does not reconstruct regime/session labels retrospectively.

## Limits and controls
- Only FORECAST records are included; NO_TRADE records require a separate analysis.
- The latest immutable outcome by evaluation timestamp and outcome ID is shown.
- Unresolved records remain visible and are not counted as success/failure.
- Cohort comparisons are descriptive and not causal.
- The module performs no execution or authorization.
