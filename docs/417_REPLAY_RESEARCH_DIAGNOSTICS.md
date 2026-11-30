# A417 — Replay Research Diagnostics

Replay Lab now adds a compact diagnostics packet alongside its existing metrics. It groups CLOSED outcomes only by explicitly supplied instrument/timeframe/methodology/regime tags (missing tags remain UNSPECIFIED), reports descriptive net-R aggregates, cost-source counts and dataset provenance gaps, and fingerprints the packet. It explicitly declares selection/survivorship limitations and does not imply independent validation, learning or trading authorization.

New module: `src/market_intelligence/replay_research_diagnostics.py`; integrated into `replay_lab.py`. Regression tests authored but NOT RUN, in accordance with PC-validation constraint. No runtime/backtest was executed.
