# A-118 — Replay/cost risk-distance consistency
- Static contract hardening: per-setup cost_spec stop_distance must equal the actual entry-stop price distance used by the replay.
- This prevents a cost estimate denominated in R from silently using a different risk denominator than the replay.
- Regression tests authored; NOT EXECUTED. Research-only, no broker validation or order execution.
