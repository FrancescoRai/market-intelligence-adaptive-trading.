# Decision Review → Forecast Ledger → Outcome Calibration

## Scope
This increment adds an explicit, non-authorizing bridge from Decision Review into the immutable Forecast Ledger and a descriptive scorecard over stored outcomes.

## Workflow
1. Build the Market State snapshot and run snapshot integrity audit.
2. Evaluate scenarios and compose Decision Review.
3. Only when the review gate returns `ELIGIBLE_FOR_REVIEW`, the bridge can construct a FORECAST record from an explicitly selected active scenario. If multiple scenarios are active, the caller must explicitly select one.
4. When the review gate returns `NO_TRADE`, the bridge can create a first-class NO_TRADE record with blocker-based rationale.
5. Caller supplies the forecast horizon and frozen evaluation contract. The bridge never invents them.
6. Outcome records are separately persisted after the frozen horizon.
7. `forecast_calibration.summarize_forecast_calibration` provides descriptive scorecards.

## Frozen contract
- `evaluation` must be explicitly supplied, with its metric, timeframe, field, operator, threshold and observation policy.
- Horizon start/end are caller-supplied.
- Forecasts and outcomes remain separate immutable records.
- Calibration only scores statuses explicitly assigned by caller; mixed, indeterminate, expired, or missing outcomes are not silently counted.
- For multiple outcomes linked to one forecast, the descriptive report uses the latest evaluated outcome, while records remain unchanged.

## Scorecard dimensions
Instrument, timeframe, model version, and scenario hypothesis. Summary counts: issued, scored, success, failure, unscored. Success/failure rates are computed only on scored records.

## Limitations
This is descriptive outcome analytics, not probability calibration, profitability attribution, causal inference, or trading authorization. Status mapping must be justified and reviewed; the scorecard does not account for trade execution, transaction costs, slippage, exposure, or portfolio-level risk unless a separate measurement system supplies such information.

## Components
- `src/market_intelligence/decision_review_ledger_bridge.py`
- `src/market_intelligence/forecast_calibration.py`
- `tests/test_decision_review_ledger_bridge.py`
- `tests/test_forecast_calibration.py`
