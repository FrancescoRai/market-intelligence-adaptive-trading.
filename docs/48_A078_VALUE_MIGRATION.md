# A-078 — Value Migration (descriptive)

Added a deterministic session-to-session value migration measurement over profile-bin outputs. It groups profiles by instrument, session and metric namespace (so TPO and volume-derived profiles remain separate), orders them by availability, and measures POC shift, VA boundary shifts and normalized VA overlap.

- Runtime module: `src/market_intelligence/value_migration.py`
- CLI: `analyze-features` now writes `value_migration.parquet` and exposes the record count.
- Evidence Graph source collection: `value_migration`.
- Test module: `tests/test_value_migration.py` (4 cases written; not run).
- Output label explicitly limits interpretation to descriptive value migration; no acceptance/rejection, trend, trade signal or execution meaning.
- Causal cutoff: only profile rows whose `available_at <= as_of` are included.

This measurement inherits the limitations of the source profiles (including OHLC volume/TPO proxies) and does not independently validate value or market acceptance.
