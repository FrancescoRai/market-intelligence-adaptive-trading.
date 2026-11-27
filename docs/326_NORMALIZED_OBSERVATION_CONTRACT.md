# A326 — Normalized Market Observation Contract
- Implemented `normalized_market_observation.py`: uniform record with source, instrument, timeframe, observed_at, available_at, kind, values, provenance ref and content-derived identity.
- Validates timezone-aware clocks, finite numeric fields, OHLC envelope; stable ID and dedup helper; cutoff visibility filter.
- Contract is provider-neutral; no provider integration implied.
- Tests authored, NOT RUN.
- Caveat: provider semantics, symbol mapping, adjustment policy, calendars, and source-specific QA must be adapter-specific.
