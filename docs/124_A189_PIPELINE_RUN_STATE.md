# A-189 — Persistent forecast pipeline run state

Introduces a small durable run-state journal for forecast pipeline orchestration. The state stores run identity, config SHA-256, append-only checkpoints, timestamps and a sealed canonical hash. Writes use a temporary file followed by replace. Read verifies the integrity seal; explicit resume is required and checks run identity and config fingerprint. Terminal states cannot be resumed.

This tranche delivers the persistence primitive and tests but does **not yet wire checkpoint calls into A-187 orchestration or expose CLI resume**. The journal is not a lock: concurrent writers are unsupported. Hash integrity is tamper-evident, not authenticated. Tests authored, NOT EXECUTED.
