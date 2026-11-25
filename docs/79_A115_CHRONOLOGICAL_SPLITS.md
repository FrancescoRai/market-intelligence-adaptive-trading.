# A-115 — Chronological validation splits
- Added deterministic chronological partition helper for closed outcomes: train/validation/test defaults 60/20/20.
- No random shuffling; timestamps timezone-aware and strictly unique; rejects nonclosed records and empty splits.
- This is dataset partitioning only, not statistical significance or strategy validation. No tuning/optimization.
- Tests authored, NOT EXECUTED.
