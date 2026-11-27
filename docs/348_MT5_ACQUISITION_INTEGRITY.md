# A348 — MT5 closed-bar acquisition hardening

- Weekly and monthly timeframes are now included in incremental cursor-duration mapping (W1/MN1).
- Adapter no longer silently sorts/deduplicates anomalous broker rows. Duplicate or non-ascending timestamp batches are rejected before canonicalization so data-integrity anomalies cannot be erased.
- Regression test added for duplicate MT5 bar timestamps.
- Tests not run in this environment. MT5 adapter remains read-only.
