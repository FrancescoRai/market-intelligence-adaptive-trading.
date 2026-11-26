# Forecast Intelligence Integration (0.2.0)

## Scope
Read-only integration between immutable Forecast Ledger and Decision Memory. Forecast rows are linked only through explicit `forecast_refs` entries in decision records.

## Report contract
`build_forecast_intelligence_report(forecast_root, decision_root=None, instrument=None)` summarizes forecast records, latest outcomes (or `NO_OUTCOME`), explicit decision-memory links, decision types and methodology metadata.

## Diagnostics
- Linkage coverage: proportion of selected forecasts explicitly referenced by at least one decision.
- Unresolved: `NO_OUTCOME`, `MIXED`, `INDETERMINATE`, and `EXPIRED`.
- Methodology groups: exact metadata key/value grouping, no ranking or inferred effectiveness.

## Integrity
- Reads append-only records; it does not rewrite either store.
- Latest outcome is displayed, not merged into the original forecast.
- IDs are linked exactly; no fuzzy association.
- Descriptive status inventory; no causality/profitability/execution claims.

## Decision Review bridge hardening
Requires timezone-aware review cutoff and horizon, a horizon beginning no earlier than cutoff, instrument/model identity, matching evaluation timeframe, and fail-closed valid snapshot integrity for forecast eligibility. Evidence refs are validated by the downstream ledger against the information cutoff. Malformed blockers do not crash NO_TRADE construction.


## v0.4.0 context cohort extension

Explicit context labels now create descriptive cohort rows alongside methodology groups. Each context cohort includes instrument, timeframe, model version, methodology version and labels captured on the forecast record, with outcome inventory, resolution coverage and success share among resolved outcomes. No context is retroactively inferred. NO_TRADE records are counted and displayed separately and excluded from forecast outcome success/failure statistics. Link coverage denominator remains all selected record types, which is explicitly reflected in the report metadata.
