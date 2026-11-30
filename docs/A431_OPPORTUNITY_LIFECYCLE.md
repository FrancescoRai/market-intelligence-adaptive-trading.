# A431 — Opportunity lifecycle transition foundation

Introduced a deterministic state-transition contract for opportunities: identity, timezone-aware transition time, allowed transition graph, optional prior-transition linkage, hash chaining, and cutoff-based chain diagnostics. It is append-only-ready but does not yet implement a storage backend or runtime integration.

Tests authored, not executed. No runtime, test or backtest performed.