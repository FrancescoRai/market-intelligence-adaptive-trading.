# A350 — Portfolio stress input validation and fail-closed semantics

- Stress simulation schema 0.2.0 validates collection shape, exposure records, finite values, shock mappings and unique scenario IDs.
- Empty inputs, malformed exposures, invalid/non-finite shocks and duplicate scenario identifiers produce BLOCKED rather than accidental PASS/INCOMPLETE.
- Coverage gaps with valid inputs remain INCOMPLETE. Fully covered inputs yield PASS.
- Output includes execution/order/live flags all false.
- Regression tests authored; not run in this environment.
- Limitation: linear factor approximation only; not a full portfolio risk model.
