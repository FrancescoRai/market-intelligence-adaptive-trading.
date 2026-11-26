# A-192 — Provenance verification

Adds manifest integrity verification and optional file hash verification. Verifies the canonical manifest SHA-256 and then re-hashes current files to detect changed/missing input files. This distinguishes integrity of the manifest record from whether its inputs remain unchanged. Tests authored for file mutation and manifest mutation; not executed.
