# A-168 — Persisted Market Review CLI

## Delivered
A CLI entry point, `market-review-snapshot`, now composes and persists a deterministic read-only review from frozen caller-supplied JSON:
- evidence graph (`--graph`)
- context snapshot matching graph instrument/cutoff (`--context`)
- reviewed scenario config (`--scenarios-config`)

Reports are stored atomically under `data/market_reviews/<instrument>/<review_id>.json`. The command prints review ID, scenario statuses, assessment classification, fingerprint, risk-review and execution states, and output path.

## Usage
```shell
python -m market_intelligence.cli market-review-snapshot --graph evidence_graph.json --context context.json --scenarios-config scenarios.json
```
The CLI assumes the repository's normal package invocation/environment. Input snapshots must already exist and be frozen; this command does not fetch MT5 data, refresh feeds, or verify source quality independently.

## Guardrails
- Read-only composition; no orders or risk authorization.
- Fail-fast input validation and atomic report replacement.
- JSON serialization rejects non-finite values.
- The review's own fingerprint provides deterministic identity for its input composition.

## Verification
CLI regression checks authored, NOT EXECUTED locally.
