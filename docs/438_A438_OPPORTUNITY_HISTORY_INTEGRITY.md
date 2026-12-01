# A438 — Opportunity History Integrity Diagnostics

Introduces a read-only integrity auditor for append-only opportunity history.

- Hash checks, identity uniqueness, chronology diagnostics and cutoff exclusion.
- Malformed events surfaced with typed errors instead of silently appearing clean.
- No repair or mutation performed.
- Tests authored, not executed.
