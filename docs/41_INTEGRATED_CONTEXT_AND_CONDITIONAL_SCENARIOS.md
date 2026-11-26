# Integrated Context and Scenario Candidate Layer

## A-292 — Integrated Market Context Pipeline
`integrated_market_context_pipeline.py` connects caller-supplied normalized bars to OHLC validation, continuity inspection, causal quantitative features, heuristic regime labels, and point-in-time multi-timeframe aggregation. It creates a content-hashed context bundle. It does not acquire data or authorize trading.

## A-293 — Conditional Scenario Candidate Builder
`conditional_scenario_candidates.py` generates conditional structural hypotheses from confirmed swings and regime context. Candidates are deliberately incomplete: no probability, entry, target, or execution authorization. They are not forecasts or trade recommendations.

## Entry points
These are library APIs for now:
- `build_integrated_market_context(timeframe_bars, instrument, source, as_of, broker=None)`
- `persist_integrated_market_context(bundle, path)`
- `build_conditional_scenario_candidates(context, as_of)`

## Limitations
- Bars must be normalized and supplied by caller.
- Next observed candle timestamp is the conservative availability proxy.
- Gap analysis is descriptive and not session-calendar aware.
- Regime thresholds are heuristic.
- Scenario generation is preliminary and intentionally not probabilistic.
- No runtime tests were executed; test file is authored for local execution only.
