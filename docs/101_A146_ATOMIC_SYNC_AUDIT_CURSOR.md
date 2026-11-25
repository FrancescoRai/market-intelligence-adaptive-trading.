# A-146 — Atomic sync audit and cursor advancement

## Change
The sync command now delegates success/partial-sync persistence to SQLiteStore.record_sync_and_advance_cursor(). The operation opens one SQLite transaction, writes the sync-run audit record, and optionally advances the cursor. A cursor update failure rolls back the corresponding audit insertion, eliminating the prior split-write inconsistency.

## Behavior
- Normal sync: audit SUCCESS + cursor advancement are in one transaction.
- Truncated/partial sync: PARTIAL_CURSOR_HELD audit is persisted transactionally without cursor advancement.
- Cursor update failure: transaction rollback prevents an audit record claiming completion while cursor advancement failed.
- Parquet/manifest verification still precedes metadata transaction. Filesystem and database are not a single transaction; retry and partition idempotency remain follow-up concerns.

## Tests authored
`tests/test_sync_atomicity.py` covers atomic success, partial cursor-held persistence and forced cursor failure rollback.

Tests not executed in this environment. MT5 runtime not verified.
