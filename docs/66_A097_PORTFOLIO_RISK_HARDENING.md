# A-097 — Portfolio stop-risk hardening and sizing bridge

- Static hardening of the A-096 aggregator: duplicate position tickets invalidate aggregation; instrument snapshot's own symbol must match position symbol; Decimal calculation precision explicitly set to 50 digits.
- Open-risk aggregate is now withheld unless every reported position was successfully validated and calculated; partial totals cannot be mistaken for complete exposure.
- Added `evaluate_portfolio_stop_risk_from_sizing`: consumes only a `SIZED_CANDIDATE` result, validates candidate loss estimate and account snapshot identity, then delegates to the aggregator. Does not bypass sizing.
- Added regression tests for duplicate tickets, instrument symbol mismatch, rejected sizing result, and snapshot mismatch.
- Tests NOT EXECUTED; static changes only. Pending orders remain explicitly excluded unless their absence is verified. Still not execution authorization.

- Added stable JSON-friendly report serialization ('portfolio-stop-risk-1'), preserving Decimal values as strings, and a regression test. Tests remain NOT EXECUTED.
