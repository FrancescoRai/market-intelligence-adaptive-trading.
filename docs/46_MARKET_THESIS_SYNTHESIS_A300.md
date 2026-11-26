# A-300 — Market Thesis Synthesis Engine (first cognition layer)

## What it does
The deterministic `market_thesis_synthesis.py` synthesizes causal timeframe feature rows into a structured thesis card. It surfaces bias, regime, observed evidence, cross-timeframe conflict, gaps and conditional scenario references.

## Output
- Bias: BULLISH / BEARISH / NEUTRAL / MIXED / UNKNOWN.
- Coverage class, not a calibrated confidence score.
- Per-timeframe regime and directional interpretation.
- Supporting evidence and disagreement flags.
- Explicit uncertainty/gap list.
- Scenario references and content hash.

## Scope limitations
This is a first deterministic synthesis layer, not the promised market reasoning agent. It does not ingest macro, news, intermarket, volume profile, positioning, orderflow or methodology assessments unless they are explicitly provided (currently not consumed). No calibrated forecasting, probability or execution logic.

## Validation
Tests authored; not run. Source readback only.
