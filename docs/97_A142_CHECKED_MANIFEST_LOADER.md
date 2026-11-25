# A-142 — Checked manifest loader

Adds a read-side loader for JSON sidecars with optional mandatory lineage verification (mandatory by default). Rejects missing files, malformed JSON, missing lineage and hash mismatches before callers consume metadata.

Tests authored, NOT EXECUTED. Not yet wired into replay or ingestion recovery.
