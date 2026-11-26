# Forecast Intelligence Report v0.3.0

The integrated report now combines forecast outcome inventory, exact-ID Decision Memory linkage, methodology grouping, unresolved tracking, and resolved-coverage metrics.

## Summary metrics
- Resolved and unresolved forecast counts
- Resolution coverage over selected records
- Success and failure counts using frozen status classification
- Success share of resolved forecasts only (nullable when no resolved records)

## Cohort expansion
Methodology metadata supports both JSON objects and JSON lists. The report preserves the recorded metadata without silently coercing list metadata into an unspecified bucket. Group scorecards include resolution count, unresolved count, status inventory and success share.

## Interpretation safeguards
- Status-derived classifications are not P&L or win-rate measures.
- No causal attribution or methodology ranking is inferred.
- NO_TRADE records are not treated as forecast success/failure.
- Exact forecast IDs remain the sole decision linkage key.
- Empty denominators yield null rates.
- Report is read-only and does not authorize execution.
