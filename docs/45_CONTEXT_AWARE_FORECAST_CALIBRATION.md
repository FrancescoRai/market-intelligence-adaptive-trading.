# Context-aware forecast calibration v0.2.0

Calibration scorecards now include explicitly captured `context_labels` as a grouping dimension alongside instrument, timeframe, model version, hypothesis, and methodology-version metadata.

## Context integrity
- Labels are accepted only from the forecast record; this module does not retrospectively classify historical candles.
- The cohort key is deterministic JSON, sorted and compact.
- Non-dictionary/list context is represented as an empty object rather than silently coercing arbitrary types.
- Existing overall aggregate remains available and is not split by context.
- Outcome IDs remain included in each cohort record for traceability.

## Interpretation safeguards
Context-aware cohorts are descriptive. They can become very small and are not a causal estimate, statistical ranking, profitability claim, or probability calibration. A future analytical layer should provide sample-size thresholds, uncertainty intervals, preregistered comparisons, and out-of-sample validation before any adaptive weighting is considered.
