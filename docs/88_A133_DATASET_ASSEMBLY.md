# A-133 — Dataset assembly

Deterministic assembly of validated normalized OHLC chunks. Validates every input chunk, checks requested instrument/timeframe, merges and sorts chronologically, rejects overlaps, revalidates combined output and emits a manifest including source identities and SHA-256 fingerprint.

Tests authored, NOT EXECUTED. No runtime verification.
