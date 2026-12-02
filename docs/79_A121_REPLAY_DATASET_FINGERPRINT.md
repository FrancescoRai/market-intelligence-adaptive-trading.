# A-121 — Replay dataset provenance fingerprint

Date: 2026-11-25

## Change
- Replay Lab accepts optional `dataset_metadata` (object) and returns it with the report.
- The report computes a SHA-256 fingerprint over canonical JSON of the supplied setups and candle map (sorted object keys, compact separators, UTF-8). This supports identity/reproducibility checks of the exact replay input payload.
- If metadata is omitted, the report explicitly marks source identity/coverage as UNSPECIFIED.
- Schema advances to replay-lab/0.4.

## Replay Lab 0.5 — split isolation (2 December 2026)

- `fingerprint_replay_dataset` fingerprints setups, candles and metadata before split assignment; a split manifest must bind to that exact fingerprint and its canonical hash must verify.
- Split evaluation requires ordered, non-overlapping TRAIN and TEST periods (VALIDATION optional). Each trade's candles are truncated at its assigned period end, so later bars cannot close a prior-period position.
- The report returns descriptive metrics per split role and retains `validation_claim=NOT_ESTABLISHED`; separate metrics do not establish OOS evidence.
- Replay Lab output schema: `replay-lab/0.5`.

## Replay Lab CLI — offline execution (2 December 2026)

Run with `miat-replay-lab --setups-json setups.json --candles-json candles.json --dataset-metadata-json dataset.json --split-manifest-json split.json --output report.json`. `--split-manifest-json` is optional, but when supplied its integrity and data binding are enforced. Costs belong to each setup as explicit `costs_r` or a complete `cost_spec`.

The CLI rejects duplicate JSON keys and nonstandard numeric constants, writes the report by temp-file replacement, and includes a SHA-256 report hash. Reports preserve `validation_claim=NOT_ESTABLISHED`; this interface is offline/research-only and never authorizes trading.

## Limits
- Fingerprint proves payload identity, not authenticity, correctness, completeness, broker quality, or causal validity.
- Metadata is user-supplied and is not independently verified.
- Tests authored, NOT EXECUTED; runtime and MT5 NOT VERIFIED.
