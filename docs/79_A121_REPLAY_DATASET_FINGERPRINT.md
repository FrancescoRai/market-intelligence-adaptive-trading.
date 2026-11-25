# A-121 — Replay dataset provenance fingerprint

Date: 2026-11-25

## Change
- Replay Lab accepts optional `dataset_metadata` (object) and returns it with the report.
- The report computes a SHA-256 fingerprint over canonical JSON of the supplied setups and candle map (sorted object keys, compact separators, UTF-8). This supports identity/reproducibility checks of the exact replay input payload.
- If metadata is omitted, the report explicitly marks source identity/coverage as UNSPECIFIED.
- Schema advances to replay-lab/0.4.

## Limits
- Fingerprint proves payload identity, not authenticity, correctness, completeness, broker quality, or causal validity.
- Metadata is user-supplied and is not independently verified.
- Tests authored, NOT EXECUTED; runtime and MT5 NOT VERIFIED.
