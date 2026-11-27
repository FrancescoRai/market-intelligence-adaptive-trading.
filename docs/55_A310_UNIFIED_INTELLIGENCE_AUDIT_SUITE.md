# A310 — Unified Intelligence Audit Suite

`intelligence_audit_suite.py` composes four existing read-only sections:
- Forecast Ledger coverage/integrity;
- Forecast feedback diagnostics;
- Decision Memory review;
- optional scenario lifecycle monitoring.

It reports explicit NOT_SUPPLIED when scenario evaluations are not passed, preserving honest coverage. The suite does not run market acquisition, scenario generation, risk sizing or execution.

Test written, not executed.
- module 5c10d96c3f2b646af484893c64c7302d9d3c6728
- test 3c5b2c3c89f02e370268dc0ef7bcc65d95979f39

## Local invocation (Python API)
From the repository root after installing the project dependencies:

```python
from pathlib import Path
from market_intelligence.intelligence_audit_suite import run_intelligence_audit_suite

report = run_intelligence_audit_suite(
    instrument="XAUUSD",
    forecast_root=Path("data/forecast_ledger"),
    decision_root=Path("data/decision_memory"),
)
print(report["suite_hash"])
print(report["section_statuses"])
```

Provide `scenario_evaluations` and a timezone-aware `as_of` only when scenario lifecycle monitoring is intended. The API call performs no trading or market refresh.
