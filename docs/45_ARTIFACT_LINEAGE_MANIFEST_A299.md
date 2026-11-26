# A-299 — Artifact Lineage Manifest

## Purpose
Create an explicit immutable linkage record for the data/context/scenario/review stages, including artifact role, path, content SHA-256, size, schema version, observation time and parent IDs.

## API
- `build_lineage_manifest(...)`: constructs a canonical hash-protected manifest.
- `verify_lineage_manifest(...)`: verifies manifest hash and optionally re-hashes all files.

## Semantics
The manifest documents recorded artifacts and their declared dependency relationships. It is not a semantic validator, quality certificate, forecast, signal, authorization or guarantee. Missing artifact files are recorded as missing at build time and cannot pass file verification.

## Workflow linkage
The intended lineage graph is:
`Parquet/raw inputs -> integrated context -> conditional scenario snapshot -> review report`.
Each node should be identified by stable artifact ID and parent IDs. The current MT5/offline workflows have not yet been modified to emit this manifest automatically; this is the next integration step.

## Verification
Test cases authored but not run. No GitHub test execution, local tests, Actions/CI, MT5 runtime or backtesting.
