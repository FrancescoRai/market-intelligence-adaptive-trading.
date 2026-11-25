# A-148 — Verified replay archive loader

- Introduced `load_verified_replay_dataset`: local Parquet + adjacent `.manifest.json` sidecar.
- Rebuilds canonical assembly fingerprint from actual Parquet content; validates symbol/timeframe homogeneity and requested timeframe.
- Requires checked lineage by default, internal manifest consistency, declared row count/fingerprint/instrument/timeframe comparisons, and Replay preflight.
- Returns an explicitly non-authorizing replay payload. No order/live permission.
- Tests authored for valid archive, tampered data and missing sidecar. NOT EXECUTED in this environment.
- Limitation: pandas/Parquet dependencies and freshness calendar assumptions require local validation; lineage verifies integrity, not source authenticity.
