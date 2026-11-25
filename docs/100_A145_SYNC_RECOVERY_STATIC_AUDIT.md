# A-145 — Static Sync Recovery Audit (2026-11-25)

## Scope
Reviewed current `cmd_sync`, manifest read-back path and Replay Lab fingerprint section via repository source. This is a static review; local execution is blocked in this environment (GitHub hostname unavailable to container clone; tests are not executed).

## Confirmed flow
Fetch → dataset pipeline → OHLC quality → Parquet write → lineage manifest → atomic manifest export → checked read-back → consistency check → instrument record → cursor advance (unless adapter truncation flag) → sync record.

## Risks / findings
1. **Cursor and audit record are not a single transaction.** Cursor advances before `record_sync`. If recording the success row fails after cursor advancement, exception handling may write a FAILED record (if possible), but the cursor may already have advanced. This creates an ambiguous operational history.
2. **Multi-output write assumptions:** `manifest_path` is derived from `output_paths[0]`; ensure the adapter contract always returns nonempty output paths. Static inspection suggests normal save path does, but failure/empty contract is not formally enforced.
3. **Partial persistence:** Parquet may persist while manifest export/read-back fails. Cursor is held, allowing a retry, but duplicate/overwrite behavior of partition writes must be explicitly tested.
4. **Sync failure recording is best-effort.** Failure metadata recording exceptions are silently swallowed. A separate durable failure log or surfaced secondary failure is needed.
5. **Replay fingerprint serialization is guarded by `allow_nan=False`; good fail-closed behavior.** Fingerprint is deterministic over the submitted replay input, not proof of dataset truth.

## Recommended remediation
- Make sync attempt identity explicit and idempotent.
- Ensure cursor advance and SUCCESS audit record share a database transaction, or adopt a two-phase state machine (`PERSISTED_PENDING_CURSOR` → `CURSOR_ADVANCED`) with recovery reconciliation.
- Preserve best-effort failure-record errors in stderr and/or a durable recovery journal.
- Add crash-point tests for every persistence phase; validate re-sync idempotency on partition output.
- Execute full suite on the Windows/MT5 local environment before operational claims.

## Status
Static audit only. No runtime execution, MT5 connection, broker data verification, or test-suite pass claim.
