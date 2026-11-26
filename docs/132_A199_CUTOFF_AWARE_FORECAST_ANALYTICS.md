# A-199 — Point-in-time quality analytics

## Finding
Forecast quality analytics selected the newest ledger outcome irrespective of the requested historical cutoff. This meant historic quality reports could include outcomes that had not yet been evaluated at the reporting time.

## Implementation
- Added optional timezone-aware `as_of` cutoff to `build_forecast_quality_report`.
- Filter outcomes by evaluated_at <= cutoff before calculating coverage, latest-status counts, group metrics, and rollups.
- Report embeds normalized cutoff.
- Pipeline passes its declared cutoff to analytics.

## Test
Regression test creates an outcome after cutoff and asserts it is excluded from coverage/history counts.

## Limitations
Test authored but not executed. Descriptive condition-frequency metrics are not calibrated probabilities or P&L metrics.
