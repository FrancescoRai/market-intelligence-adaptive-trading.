# A382 — Scenario ranking wired into runtime shadow cycle

The deterministic conditional scenario ranking engine is now invoked by the local runtime shadow cycle. It receives the causal scenario bundle and timeframe evidence scores with availability timestamps, then contributes a separate descriptive ranking snapshot to the cycle packet and local-agent perception payload.

The ranking remains distinct from scenario prioritization and decision classification: it is an additional comparison lens, not a trade signal. Future evidence is filtered by cutoff inside the ranking engine. The runtime packet includes the ranking result for review and traceability.

Regression test added to assert wiring. Tests were authored but not executed. PC/runtime verification remains deferred to the planned readiness phase.

Execution, order submission and live trading remain disabled.
