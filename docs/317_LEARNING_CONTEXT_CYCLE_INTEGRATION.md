# A317 — Learning Context Compiler & offline cycle integration repair

## Implemented
- New `learning_context_compiler.py`: reads immutable Forecast Ledger records and linked outcomes, filters instrument and future records/outcomes against a strict as-of cutoff, produces descriptive methodology/timeframe summaries and recent review rows, and carries NO_TRADE declarations.
- Rebuilt `offline_intelligence_cycle.py` to remove literal escaped-newline corruption in the source and wire learning context into the request packet. Added opt-in local reasoner invocation arguments (`invoke_local_model`, `local_model`) that remain disabled by default.
- Reasoner request now receives a context evidence registry. The current registry extracts IDs only from the persisted evidence graph nodes; additional domain source IDs and comprehensive evidence mapping still need work.
- Cycle packet schema advanced to 0.1.4.

## Test
Contract tests mock immutable ledger reads and verify cutoff exclusion, descriptive grouping and NO-TRADE inclusion. Authored but NOT EXECUTED. Source static readback performed, no runtime claim.
