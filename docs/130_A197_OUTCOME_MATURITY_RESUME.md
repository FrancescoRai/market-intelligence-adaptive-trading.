# A-197 — Outcome maturity re-evaluation on resume

## Defect
The orchestrator cached outcome jobs marked `SKIPPED_NOT_MATURE` as completed. A resumed run could therefore never re-evaluate that job after its forecast horizon elapsed.

## Change
- `_cached()` treats `SKIPPED_NOT_MATURE` like a retryable/non-cacheable result.
- The checkpoint for such a job is recorded as `RUNNING` rather than `COMPLETED`, so cache lookup on resume does not freeze the skip decision.
- Failed outcome jobs remain retryable.
- Added regression tests for both cases.

## Limitations
Tests authored, not executed. Static readback only. This does not validate MT5, outcome data, full crash recovery, trading risk, or execution. No trading authorization.
