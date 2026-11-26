# A-302 — Offline Intelligence Cycle

New entry point `run_offline_intelligence_cycle` composes the existing offline Parquet review into a single packet: context, scenarios, thesis, horizon outlook and lineage verification.

## Run locally
```python
from market_intelligence.offline_intelligence_cycle import run_offline_intelligence_cycle
packet = run_offline_intelligence_cycle(symbol="EURUSD")
print(packet["status"], packet["thesis"]["market_directional_bias"])
```
Requires the project's configured local OHLC Parquet partitions and dependencies. Default outlook horizons M15/H1/H4/D1 require the corresponding feature state in the context. No network, MT5 acquisition or order submission.

## Caveat
Static contract review only. Runtime validation and tests not executed. The workflow must be run on the user's PC.
