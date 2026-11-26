# Forecast Error Analysis and Methodology Scorecards

## Increment
The calibration summary now partitions scorecards by methodology version metadata in addition to instrument, timeframe, model version and hypothesis. Methodology metadata is encoded deterministically for grouping.

## Forecast error analysis
`forecast_error_analysis.py` provides a status inventory for forecast records, including unresolved/no-outcome records. It does not infer causal attribution or methodology blame.

## Scorecard rules
- Success and failure status mappings are explicit.
- Mapping sets cannot be empty or overlap.
- Invalid status mapping values are rejected.
- Outcome records are never mutated by analytics.
- Latest evaluated outcome is used for the descriptive current-state row.
- Ambiguous statuses remain unresolved.
- No outcome remains distinct from failure.

## Next requirements
Causal analysis must be built separately with source provenance, point-in-time-safe replay, methodology version lineage, market regime labels and controlled comparison designs. Simple hit rates cannot establish expectancy, causal value, robustness or profitability.


## Context-aware descriptive cohorts (0.2.0)

Error analysis exposes deterministic cohorts partitioned by instrument, timeframe, model version, explicit methodology version metadata, explicitly captured context labels, and latest outcome status. Context labels (such as regime or session) are not inferred from post-forecast price data: callers must capture them at issuance. This is a descriptive partition only; it does not establish that a methodology or regime caused an outcome.
