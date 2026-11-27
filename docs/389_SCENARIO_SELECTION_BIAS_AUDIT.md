# A389 — Scenario Selection Bias Audit

The runtime now records the entire scenario candidate set alongside its ranking and shadow decision. Each record includes a deterministic ordinal, descriptive score/components, selected/not-selected status, lifecycle state, reason codes and candidate digest.

The audit is cutoff-bound and hashed. It retains candidates excluded from the decision so future evaluation can measure selection effects rather than only study the chosen hypothesis.

This is descriptive telemetry only: it does not alter ranking, decision, risk, forecasts or execution. Execution authorization, order submission and live trading remain disabled.

Tests authored and deliberately not executed pending the planned local readiness validation.
