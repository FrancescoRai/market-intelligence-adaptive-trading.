# A383 — Scenario lifecycle-aware ranking

The scenario ranking engine now optionally consumes lifecycle evaluation keyed by scenario ID. Trigger-confirmed scenarios receive a modest descriptive adjustment; invalidated, expired or errored evaluations receive a suppressive adjustment that clamps ranking to zero. Lifecycle status and modifier are exposed in the ranking row and components.

The runtime shadow cycle computes lifecycle outcomes before scenario ranking and passes those outcomes to the ranking function. The ranking remains independent from execution and decision authorization. No probability or calibrated likelihood is introduced.

Tests authored for lifecycle modifiers and cutoff exclusion; NOT RUN. Local runtime and PC verification are deferred to the readiness milestone. Execution and live flags remain false.
