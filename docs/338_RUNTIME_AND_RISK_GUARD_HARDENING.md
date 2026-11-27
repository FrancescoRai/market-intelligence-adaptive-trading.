# A338 — Runtime cutoff and portfolio guard hardening

## Code changes
- `runtime_shadow_cycle.py`: reject invalid/empty symbol, malformed/empty timeframe collection and duplicates; require timezone-aware ISO `as_of`; normalize cutoff to UTC before reading historical partitions.
- `portfolio_risk_guard.py`: reject bool equity/limit inputs; invalid/non-mapping limits and malformed positions fail closed; safe validation before limit comparisons; schema bumped to 0.1.1.
- Added regression tests for cutoff, symbol/timeframes and risk guard malformed values.

## Verification
Tests have been authored, but not run. This change does not authorize execution or order submission.
