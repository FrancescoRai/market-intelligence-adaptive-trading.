# A-213 — Decision Review / Decision Memory integration

## Delivered
- New `decision_review_memory_adapter.py`: converts a Decision Review into a normalized append-only Decision Memory observation.
- Stable deterministic decision IDs derived from instrument, cutoff, gate result, selected scenario and blocker set.
- Scenario references, matched trigger/invalidation evidence IDs and availability timestamps, review context, risk assessment and conflict metadata retained.
- `record_review()` delegates persistence to the existing immutable memory writer and accepts optional forecast-root override.

## Guardrails
- NO_TRADE maps to NO_TRADE; ELIGIBLE_FOR_REVIEW is mapped to DEFER, never to trade approval.
- External authorization is NOT_REQUESTED; adapter cannot issue orders or assert execution.
- Review cutoff becomes decision/information cutoff; record time cannot precede it.
- Evidence links are PIT-checked by Decision Memory validation.

## Tests
Added `tests/test_decision_review_memory_adapter.py` for deterministic record construction and recording-time bounds. Tests are authored, not executed in this environment.
