# A-101 — Baseline-to-loss-limit bridge

This small bridge consumes the persisted baseline object and delegates calculation to the existing account loss/drawdown evaluator.

- Missing baseline or account/date mismatch fail closed.
- Does not create, reset, or infer baselines.
- Does not read broker data or execute trades.
- The UTC date/session is an explicit caller input.
- Tests authored; execution not verified.
