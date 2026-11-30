# A423 — Paper State Reconciliation

Introduces deterministic, read-only reconciliation of canonical paper trade rows and append-only lifecycle events.

- Cross-checks OPEN/CLOSED state, version, expected event counts/order, OPENED/CLOSED payload values, timestamps and orphan events.
- Produces per-trade issue codes and a canonical SHA-256 report hash.
- Status is CONSISTENT only when no findings exist; otherwise INCONSISTENT.
- Integrated into the runtime shadow-cycle packet as `paper_state_reconciliation`.
- Never repairs, mutates, authorizes or submits trades.
- Regression contract authored; NOT RUN (PC validation deferred).
