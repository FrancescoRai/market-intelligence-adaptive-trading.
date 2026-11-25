# A-107/A-108 — Hardening lifecycle e paper journal

## A-107 static hardening
- Candidate lifecycle: timestamp parsing/UTC normalization, strict JSON (NaN rejection), explicit rowcount concurrency check.
- Paper metrics: closed outcomes required, finite R values, chronology timestamp consistency/validation; profit factor undefined (None) when no losses.
- Readiness wrapper reviewed against guarded assembly exact contract; only NO_ORDER and review readiness.
- Regression tests authored; NOT EXECUTED.

## A-108 Paper trade journal
- SQLite structured trade records with OPEN/CLOSED state, versioning, candidate linkage and append-only event rows.
- Validates identity, side, finite numeric fields, protective stop relative to entry, timezone-aware open/close, close chronology, and only allows one close transition.
- Closed-result export is chronologically ordered and compatible with paper metrics.
- No broker connection or order execution; records are simulated/manual paper observations.
- Tests authored; NOT EXECUTED. No runtime validation.

## Limitations
No automatic trade simulation, price feed replay, fees/slippage, broker snapshot, or causal performance validation yet. A stored R outcome is operator supplied and not independently verified.
