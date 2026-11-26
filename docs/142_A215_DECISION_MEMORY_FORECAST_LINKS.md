# A-215 — Decision Memory Forecast Link Integration

## Change
- The Decision Review → Decision Memory adapter now accepts optional explicit forecast links.
- Added `decision_review_memory_bundle.py` helper for recording review observations linked to pre-existing immutable forecast records.
- IDs are validated by the memory validator; the linked forecast records are checked against instrument, decision time, and information cutoff by existing Decision Memory validation.
- The helper requires non-empty unique links and relies on existing immutable, idempotent write semantics.

## Boundaries
- This is not a cross-ledger transaction. Forecasts must already be stored; if memory write fails, the forecast is retained and the caller can retry.
- No trade authorization or order execution is implied.
- Tests authored; execution remains pending.
