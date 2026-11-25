# A-091 — Portfolio exposure pre-review gate

Introduces a conservative, deterministic, read-only veto gate over normalized account and open-position snapshots.

- Requires valid/fresh snapshots, matching broker/server/account scope, complete position query coverage and usable position fields.
- Flags any open position without a verified protective stop.
- Supports optional policy floor for margin level.
- Returns REVIEWABLE/BLOCKED with stable reason codes and snapshot IDs.
- Does NOT compute portfolio loss, correlated risk, pending-order exposure, margin impact of a new candidate, VaR, or sizing. It is not permission to trade and is not wired to order execution.
- Tests authored but not executed; runtime validation unavailable.

