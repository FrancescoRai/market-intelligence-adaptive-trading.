# A-218 — Lifecycle controller resume-state validation

Hardened controller resume by validating persisted state schema, job collection shape, and each checkpoint entry before trusting cached results. Resume still requires explicit caller intent and an exact normalized input fingerprint.
