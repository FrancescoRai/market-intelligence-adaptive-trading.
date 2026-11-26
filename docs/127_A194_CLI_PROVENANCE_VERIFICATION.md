# A-194 — CLI provenance verification

- Added `verify-pipeline-provenance --manifest <manifest.json>`: validates manifest canonical hash and hashes of current input/config files.
- `--skip-files` allows self-integrity-only verification; this is not a source authenticity guarantee.
- Exit codes: 0 VERIFIED, 2 files mismatch, 1 malformed manifest/operational error.
- Tests authored for clean verification and changed-input mismatch. NOT EXECUTED.
- Readback only; no local runtime, Windows or pytest verification. No trading or order authorization.
