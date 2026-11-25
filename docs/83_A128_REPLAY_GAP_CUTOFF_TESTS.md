# A-128 — Replay gap and cutoff regression tests

Added deterministic regression fixtures for replay execution assumptions:
- Long stop-gap case asserts exit at candle open and gross R reflecting gap slippage.
- Short target-gap case asserts target gap exit at candle open, not target level.
- Pre-cutoff candle is ignored for outcome determination while chronology of supplied candles remains validated.

These tests are authored only; they have NOT been executed. No runtime, broker, MT5 or live execution validation is implied. OHLC replay remains an approximation and does not model spread dynamics, queue position, partial fills, liquidity or intrabar path.

Commit: tests 84755942c6233bd2f17a6b16b63fa86df1cb0f73.
