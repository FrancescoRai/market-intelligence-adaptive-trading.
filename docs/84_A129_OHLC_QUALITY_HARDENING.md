# A-129 — OHLC Data Quality Hardening

Static review and implementation hardening of normalized OHLC quality validation.

- Reject non-tabular input instead of raising an uncontrolled attribute error.
- Numeric conversion is checked for NaN/non-numeric and non-finite values (NaN/Infinity) across OHLC and tick volume.
- Structural OHLC relationships and negative volume remain fail-closed.
- Zero-range bars are now warnings on individual bars, rather than only when every bar in a batch has zero range.
- Homogeneous symbol/timeframe/source provenance remains required.

Regression fixtures added for non-finite values, individual zero-range warning and invalid input shape.

Tests authored, NOT EXECUTED. This is static repository work only: runtime, feed, broker and MT5 validation are not established.
