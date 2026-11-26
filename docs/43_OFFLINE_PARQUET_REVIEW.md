# A-297 — Offline Parquet Review

`offline_parquet_review_workflow.py` adds a second review path that consumes the existing local OHLC Parquet partitions only. It does not initialize MT5, use network connections, or make broker calls.

Example:
```python
from market_intelligence.offline_parquet_review_workflow import run_offline_parquet_review
report = run_offline_parquet_review(symbol="EURUSD")
print(report)
```

The workflow:
1. discovers local partitions for requested timeframes;
2. reads and merges them, removes duplicate timestamps and applies the cutoff;
3. creates context and scenario snapshots;
4. calls the unified review bridge;
5. reports the evidence inventory and blocker status.

It is dependent on previously acquired local data. Runtime not verified; no test execution performed.
