# A341 — Missing input gates and methodology coverage

- Missing economic calendar now yields NOT_RUN, not a permissive PASS.
- Gate aggregation treats absent event calendar as incomplete.
- Methodology evidence coverage is interpreted using its actual summary contract: conflicting evidence blocks, complete coverage passes, incomplete coverage remains incomplete.
- Regression tests authored for missing calendar and methodology conflict handling.
- Tests not executed locally.
