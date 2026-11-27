# A380 — Conditional Scenario Ranking Engine

Adds deterministic ranking for conditional hypotheses with visible components: structural definition, invalidation completeness, evidence quality, quantitative confluence and optional cutoff-filtered timeframe alignment/conflict.

Ranking scores are bounded 0–100 heuristic indices and not probabilities, returns, confidence calibration or execution permission. Candidate objects are preserved for traceability; future timeframe evidence is ignored. Stable tie-breaking by scenario ID supports reproducible output.

Tests authored, NOT RUN (local final validation deferred).
