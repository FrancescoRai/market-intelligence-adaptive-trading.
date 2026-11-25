# A-098 — Account loss limits

Added a pure deterministic veto evaluating:
- session loss relative to supplied session-start equity;
- account drawdown relative to supplied peak equity;
- positive fractional caps and baseline/session identity;
- explicit status WITHIN_LIMIT, BLOCKED or INSUFFICIENT_DATA.

Inputs include a session ID and baseline session ID to avoid implicit reset inference. The module does not persist/reset baselines, derive broker-day timezone, evaluate pending orders, or authorize execution. Tests authored, not executed.
