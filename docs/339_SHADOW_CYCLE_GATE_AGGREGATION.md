# A339 — Shadow-cycle gate aggregation

- Added a deterministic aggregate gate summary to the runtime shadow cycle.
- The packet now distinguishes BLOCKED, REVIEW_ONLY_INCOMPLETE and REVIEW_ONLY_READY. READY is only a complete review packet; it never authorizes orders.
- Gate summary includes data quality, freshness, event window, decision, candidate risk (when applicable), portfolio risk, stress and evidence-ledger gates.
- Missing portfolio/stress inputs or insufficient evidence breadth prevent REVIEW_ONLY_READY.
- Candidate-risk failure blocks a TRADE_CANDIDATE review.
- Regression tests authored in tests/test_runtime_cycle_gate_aggregation.py. Not executed in this environment.
- Commit code: 0f283524157b54fbb97e00c247777877e1582160
- Commit tests: dd391c65249a04aa30c94729e651f043c13d82ee
