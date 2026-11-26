# Forecast metadata coverage audit

The `forecast_metadata_quality` module reports whether forecast records carry explicit methodology and context metadata useful for analysis.

## Coverage fields
- Methodology version metadata
- Forecast-time context labels
- Model version
- Timeframe

The audit also inventories methodology keys and context-label keys, and returns IDs with missing or malformed metadata. NO_TRADE declarations are counted separately and do not contribute to the forecast metadata denominator.

## Interpretation
Coverage is a completeness diagnostic, not a score of forecast quality. Missing data is not inferred. The audit is read-only, and no repair, decision, or execution semantics are implied.

## Usage
Import `audit_forecast_metadata` from `market_intelligence.forecast_metadata_quality`, passing the forecast ledger root and optional instrument filter.
