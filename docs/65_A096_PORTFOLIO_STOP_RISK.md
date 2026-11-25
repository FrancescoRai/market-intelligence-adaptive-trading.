# A-096 — Portfolio stop-risk aggregation (first slice)

Implemented a pure read-only aggregate calculator for stop-defined open position risk plus one candidate risk input.

- Uses current price to stop distance, verified tick-size/loss-value, volume, account currency, fresh/valid account/instrument/exposure snapshots, and identity alignment.
- Applies explicit portfolio risk fraction cap against equity; returns WITHIN_LIMIT, BLOCKED, or INSUFFICIENT_DATA.
- Pending-order exposure must be explicitly verified absent for this slice; otherwise fail closed.
- Excludes margin projection, correlated-risk adjustment, pending orders when present, FX conversions, execution, and authorization. Candidate risk is supplied from upstream sizing result, not calculated here.
- Tests authored; NOT EXECUTED. Static only.
