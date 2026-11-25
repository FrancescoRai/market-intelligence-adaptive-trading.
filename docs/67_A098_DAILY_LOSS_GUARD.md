# A-098 — Daily loss guard (calculation-only)

- Added deterministic guard comparing current equity with a supplied session-start equity anchor and configured maximum daily loss fraction.
- Requires aware UTC timestamps, same UTC session date, valid account scope, positive equity inputs and bounded policy fraction. Missing/invalid inputs return INSUFFICIENT_DATA.
- Status BREACHED at or beyond the configured threshold; result includes loss amount/fraction and limit amount.
- JSON-friendly diagnostic serialization included.
- This slice is not a persisted session-anchor manager, broker/account snapshot connector, order cancellation mechanism, or trading kill-switch implementation. The guard must be wired to verified session snapshots and an enforcement orchestrator before it can protect a live account.
- Tests authored, NOT EXECUTED.

- Added CLI command `evaluate-daily-loss-guard --input FILE [--output FILE]`; returns exit code 0 for WITHIN_LIMIT, 2 for other guard statuses. Input is user-provided snapshot data and not automatically sourced/verified from MT5.
