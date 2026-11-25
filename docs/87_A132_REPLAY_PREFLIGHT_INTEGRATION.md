# A-132 — Replay Lab preflight integration

The Replay Lab now accepts optional `preflight_frames` (mapping keyed by setup ID), `preflight_timeframe`, optional reference time and freshness limit. When enabled, every supplied frame is checked before replay outcomes are computed; invalid quality, unsupported timeframe or configured stale data blocks the batch.

This remains opt-in for compatibility. Callers must supply their normalized quality frames; replay candle payloads themselves are not automatically assumed to contain provenance or complete OHLC fields. Fingerprint includes gate-enabled state and timeframe.

Regression tests authored, NOT EXECUTED. Runtime integration remains unverified.
