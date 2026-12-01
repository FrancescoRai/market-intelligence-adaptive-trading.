# Offline Order Intent Integrity Validator

Adds integrity validation for the review-only intent snapshots: schema, history presence, allowed transitions, chronological order, cutoff, status/version agreement, creation time, explicit non-execution flags and intent hash. Produces a diagnostic integrity hash and report; it is read-only and cannot alter the intent or submit an order. Tests written; not executed (remote-only work).
