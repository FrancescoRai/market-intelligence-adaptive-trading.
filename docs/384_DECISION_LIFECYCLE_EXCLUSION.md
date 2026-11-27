# A384 — Decision engine lifecycle exclusion

The shadow decision engine now accepts lifecycle evaluations keyed by scenario ID. Candidates in INVALIDATED, EXPIRED or ERROR lifecycle states are excluded from directional candidate selection. The runtime passes lifecycle results into the decision assessment, preventing a scenario already known to be invalidated/expired from being selected as a trade candidate.

Regression test authored for invalidated candidate exclusion. Tests NOT RUN. No execution authorization or live trading.
