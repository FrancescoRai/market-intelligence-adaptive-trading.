# A-096 — Portfolio stop-risk aggregation

Implemented a pure read-only aggregate calculator for stop-defined open-position risk, supported pending limit-order risk, and one candidate risk input.

- Uses current price to stop distance, verified tick-size/loss-value, volume, account currency, fresh/valid account/instrument/exposure snapshots, and identity alignment.
- Applies an explicit account-currency risk cap; returns a review result and never authorizes execution.
- A complete verified pending-order snapshot is required. Empty snapshots establish absence. BUY/SELL LIMIT orders are quantified from explicit limit price, protective stop, remaining quantity, and fresh identity-matched instrument tick-loss metadata.
- Stop, stop-limit, market, and other pending order types remain unsupported and fail closed because this calculator does not model gap/fill-price uncertainty.
- Runtime bundle enforces explicit maximum age and observation-time skew across account, instrument, exposure, quote, and pending-order evidence.
- Margin review remains a separate configured gate; broker-calibrated representative validation and operational acceptance are still open.
- Focused Windows/Python tests pass for aggregation, runtime bundle integration, unsupported order types, cutoff, and skew behavior. This is review-only; no broker submission or execution authorization.
