# A-141 — MT5 sync integrated dataset pipeline

`miat sync` now invokes dataset assembly/integrity preflight after MT5 fetch and OHLC validation, before cursor advancement. It emits a sidecar manifest adjacent to the first saved Parquet partition with assembly fingerprint, integrity report, and lineage. The lineage source digest represents the canonical normalized dataset fingerprint, not a raw MT5 wire-response hash; provider authenticity is not asserted. The manifest export occurs after Parquet persistence and before cursor advancement, so a sidecar failure leaves the cursor held by the sync error path (although already-written Parquet files may remain).

Tests not executed. MT5 runtime not available in this environment.
