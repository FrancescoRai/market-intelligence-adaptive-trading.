# A443 — Batch Opportunity Monitoring

Adds a batch monitor wrapper around A442, with deterministic ID uniqueness, per-row error isolation, cutoff normalization, stable summary hashing, and non-authorizing status. One malformed row does not silently disappear: it appears in diagnostics. Duplicate opportunity identities within a batch are rejected.

Tests authored; not executed.
