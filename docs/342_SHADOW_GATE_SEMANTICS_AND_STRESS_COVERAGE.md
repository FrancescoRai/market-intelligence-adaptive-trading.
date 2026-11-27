# A342 — Shadow gate semantics and stress coverage

- Unknown decision classifications now fail closed rather than silently passing.
- The evidence-ledger contract is mapped correctly: SYNTHESIZED passes, MIXED blocks, and insufficient status remains incomplete.
- The full methodology catalog is no longer treated as a mandatory checklist for every individual cycle. Missing catalog coverage is advisory; explicit contradictory evidence remains blocking and is surfaced.
- Portfolio stress simulation now emits an explicit status: BLOCKED for invalid inputs, PASS for complete valid scenario coverage, INCOMPLETE for missing/partial coverage. The output remains deterministic and review-only.
- Regression tests authored for classification, ledger mapping, methodology conflict handling and stress status. Tests are not executed in this remote-edit environment.
- No broker execution or order submission is enabled.
