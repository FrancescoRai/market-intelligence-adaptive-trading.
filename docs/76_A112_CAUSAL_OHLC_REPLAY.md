# A-112 — Causal OHLC replay primitive
- Deterministic replay for a pre-defined LONG/SHORT, entry, stop, target and costs in R.
- Validates timestamps, chronological order, OHLC consistency and causal cutoff; only candles after entry cutoff considered.
- Explicit ambiguity policy: stop first when stop and target are touched within same candle; approximation is surfaced.
- Handles opening gaps using open price and reports OPEN_AT_REPLAY_END when no level is hit.
- Costs are supplied as R; no derived spread/slippage model yet. No position sizing, portfolio effects, fills, or broker semantics.
- Tests authored, not executed. This is an OHLC research approximation and must not be used to imply reliable fill simulation.
