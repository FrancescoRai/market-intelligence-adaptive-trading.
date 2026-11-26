# A-307 — Shadow Session Lifecycle Engine

Added `shadow_session_engine.py` as an offline lifecycle/audit primitive.

- Immutable idempotent event persistence with content integrity hash.
- Explicit START/PAUSE/RESUME/CHECKPOINT/CLOSE/ABORT event vocabulary.
- State derivation from sorted event timestamps and deterministic tie-breakers.
- Invalid transitions are recorded as blockers, not silently repaired.
- Review packet hash and event integrity checks.
- Explicitly review-only and non-authorizing; not broker execution evidence.

Tests authored but not executed in this environment. This is not yet integrated into the runtime scheduler or MT5.
