# A427 — Quantitative Forecast Factor Fusion

- Conditional forecast packets now expose factor consensus, normalized bounded factor score, coverage and per-factor directional evidence using causal feature snapshots.
- Factors are EMA20/EMA50 distance, MACD histogram and rolling VWAP distance. Missing factors remain missing; coverage is explicit.
- Scenario ranking incorporates the same factor evidence as a bounded component (maximum +/-6 ranking points), with support/opposition/coverage exposed in the components.
- This remains descriptive, heuristic and uncalibrated. No probability, execution authorization or order capability is added.
- Causal cutoff, source availability and closed-bar requirements remain enforced upstream.
- Regression contract added, not executed.
