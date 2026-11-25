# A-092 — Unknown scenario status hardening

Static review found that the assessment bridge treated a scenario with an arbitrary, unrecognized status as a benign no-active-scenario outcome. This was unsafe ambiguity.

- Explicit supported states: ACTIVE, WATCH, WAITING, INVALIDATED, INSUFFICIENT_DATA, NOT_CONFIGURED.
- Unknown/malformed scenario state now leads to operator-review classification.
- Regression test authored; tests not run.
- Does not alter methodology rules or create scenario predicates.
