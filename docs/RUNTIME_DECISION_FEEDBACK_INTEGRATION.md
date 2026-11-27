# Runtime decision feedback integration

The runtime shadow cycle now exposes a read-only `decision_feedback` section.

- Historical decision records are cutoff-filtered.
- Selected conditional scenario references are linked to evaluated scenario-attribution rows when matching IDs are available.
- Decisions are reported as `OUTCOME_LINKED` or `OUTCOME_PENDING`; unmatched records are not assigned fabricated results.
- The section is included in both the final runtime packet and local-agent perception payload.
- This is descriptive retrospective linkage, not execution/fill attribution, model training, calibration or profitability evidence.
- Tests were authored but not executed. PC/runtime validation remains deferred.
- Execution authorization, order submission and live trading remain disabled.

