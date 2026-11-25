# A-131 — Replay dataset preflight

Introduces a deterministic fail-closed preflight that combines OHLC quality and coverage diagnostics.

- Produces READY/BLOCKED, blocker list and warnings, with nested quality and coverage reports.
- Rejects malformed data, unsupported coverage timeframe, and stale datasets when an explicit freshness threshold is configured.
- This is a callable primitive; existing Replay Lab entrypoints are not yet wired to enforce it. That integration remains a required follow-up.
- Tests authored, NOT EXECUTED.

