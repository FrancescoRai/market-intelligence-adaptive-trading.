# A-144 — MT5 manifest verification before cursor advancement

`cmd_sync` now reads back the generated sidecar using `load_checked_manifest`, verifies lineage SHA-256, and runs dataset manifest consistency checks before continuing toward cursor advancement. This creates a write-then-read verification barrier. No runtime validation or tests executed; file/Parquet durability and crash recovery remain unverified.
