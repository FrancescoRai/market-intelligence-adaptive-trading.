# A-221 — Lifecycle controller serialization and integrity

## Scope
- Reuse the existing cross-process state lock from the forecast pipeline run store.
- Serialize lifecycle-controller operations against the same controller state path.
- Seal controller checkpoint payloads using SHA-256 over canonical JSON and validate the seal before resume.
- Preserve immutable forecast/outcome-ledger semantics and explicit resume fingerprint checks.

## Safety and limits
The controller lock does not create a distributed transaction between controller state and the append-only forecast ledger. A crash after ledger persistence but before a checkpoint can still require reconciliation. Hash sealing detects accidental or deliberate payload alteration, but is not a keyed signature and cannot authenticate an attacker with write access who can recompute the hash. The operation remains local-data only and is not execution authorization.

## Files
- Runtime: `src/market_intelligence/forecast_lifecycle_controller.py`
- Test: `tests/test_forecast_lifecycle_controller.py`

## Verification
Test authored; not executed in this session.
