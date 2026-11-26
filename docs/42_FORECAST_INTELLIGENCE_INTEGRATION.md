# Forecast Intelligence Integration (0.1.0)

## Scope
Read-only integration between the immutable Forecast Ledger and Decision Memory. Forecast rows are linked only through explicit `forecast_refs` entries in decision records.

## Report contract
`build_forecast_intelligence_report(forecast_root, decision_root=None, instrument=None)` summarizes forecast records, their latest outcomes (or `NO_OUTCOME`), explicit decision-memory links, decision types and methodology metadata. If decision_root is omitted, the forecast root is also used as the Decision Memory root.

## Integrity
- Reads append-only records; it does not rewrite either store.
- Latest outcome is displayed, not merged into the original forecast.
- IDs are linked exactly; no fuzzy association.
- Unlinked records are shown with zero decision links.
- Descriptive status inventory; no causality/profitability/execution claims.

## Decision Review bridge hardening
Requires timezone-aware review cutoff and horizon, a horizon beginning no earlier than cutoff, instrument and model identity, matching evaluation timeframe, and fail-closed valid snapshot integrity for forecast eligibility. Explicit evidence refs are still validated by the downstream ledger against the information cutoff. Malformed blockers do not crash NO_TRADE record construction.
