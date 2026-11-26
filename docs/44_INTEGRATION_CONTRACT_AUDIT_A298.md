# A-298 — Integration Contract Audit and Repair

**Date:** 2026-11-26  
**Scope:** static contract audit of the newly connected MT5, offline-Parquet, context and review bridge workflows.

## Findings repaired

1. **Review bridge callable mismatch:** bridge invoked a nonexistent/wrong wrapper name and supplied a positional bundle although the unified review API is keyword-only. Now calls `run_unified_review` with explicit keywords.
2. **Review bridge missing artifact validation:** now validates context/scenario schema, timezone-aware cutoffs, and scenario candidate list shape before invoking the review.
3. **MT5 workflow syntax/integration damage:** malformed escaped import and stray escaped output fields were repaired; review was actually invoked and returned fields are wired into the workflow output.
4. **Offline cutoff:** converts cutoff to UTC Timestamp before filtering, avoiding string-versus-datetime comparison assumptions.
5. **Broker symbol path hygiene:** offline workflow uses the same safe-symbol partition convention as the Parquet writer.
6. **Snapshot integrity behavior:** scenario/review snapshot paths check byte content on collision rather than only a hash field.

## Remaining limitations

- This is static source review only; the workflows have not been run.
- The Parquet path/schema convention was read against the adapter writer but requires local dependency/runtime confirmation.
- The review intentionally remains blocked/incomplete: no forecast, decision, risk evidence or operational-path evidence is supplied.
- No live order execution is allowed.

## Commit sequence

- Bridge API repair: `7914914d1232dcfb0fa3e629c8e642fb2ca7d46d`
- MT5 workflow integration repair: `e60b2c5fb23eff7c9f765151f8647900649732f5`
- Offline workflow cutoff/path repair: `731ae18c5c36816a59cfba530e6fd317cff36240`
- JSON newline serialization corrections: `b1f9bd99e8aa3267d39c22ecf8a441023f34f6`, `d9b8563b58e86ae286be2e67f320b6da96a88a01`, `ed24a9d1751d590ab5251e748b7f17c9bb30012a`

**Verification status:** source readback only; no local tests, no GitHub tests, no CI/Actions, no MT5 runtime, no backtest.
