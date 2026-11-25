# A-114 — Explicit round-trip cost model
- Pure calculator: converts explicit spread ticks, slippage ticks, round-trip commission, stop distance, tick size/value and volume into cost cash and R.
- Assumptions are caller-supplied; no broker/market metadata inference or currency conversion.
- No predictive slippage or live spread estimation. Must not be treated as execution cost calibration.
- Tests authored, NOT EXECUTED.
