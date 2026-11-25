# A-134 — Provenance & lineage manifest

Introduces deterministic lineage manifests: dataset SHA-256 reference, source identifiers and content hashes, optional provider/instrument metadata, retrieval timestamps and transformation/version/parameter records. Canonical JSON produces a lineage hash. Duplicate source IDs, malformed hashes, naive timestamps and non-canonical parameters fail closed.

Tests authored, NOT EXECUTED. Does not yet persist manifests to the storage database or cryptographically prove provider authenticity.
