# A-153 — Expanded replay/paper outcome metrics

Date: 2026-11-26

## Implemented
Expanded closed-paper outcome aggregation and Replay Lab serialization with:
- Gross profit and gross loss in R
- Average win and average loss in R
- Largest win and largest loss in R
- Maximum consecutive wins and losses

Only CLOSED records are counted. OPEN records remain excluded. Undefined quantities (e.g. average loss when there are no losses, profit factor when gross loss is zero) remain null/None rather than fabricated zeroes. Streaks reset on breakeven.

## Tests
Regression tests authored for aggregates, streaks and undefined metrics. NOT EXECUTED. Runtime, Windows, MT5 and backtest remain NOT VERIFIED.

## Commits
Metrics: 1596946e3e45bb8c95960a96ae634f31c94ecf70
Replay serialization: 0b4a9a4d3f84f760c45d3aaf911947125c14c30
Tests: 9513884b18d452c90c4d5f6ac438a1b25d9f98f4
