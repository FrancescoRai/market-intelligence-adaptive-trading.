# A-165/A-166 — Market-review decision readiness regression audit

## Static integration audit
The A-164 composition test fixture contains an ACTIVE trigger scenario but no explicit invalidation criteria. The decision-assessment contract requires both trigger and invalidation definitions/evaluations, positive horizon and coverage before an ACTIVE scenario may be forwarded as READY_FOR_RISK_REVIEW.

## Changes
- A-165: assert that the incomplete fixture remains ASSESSMENT_BLOCKED and exposes the invalidation requirement.
- A-166: positive-path regression fixture adds a defined invalidation predicate that is not matched by current evidence; with other briefing gates passing, the composed assessment should become ASSESSMENT_READY_FOR_RISK_REVIEW.
- Both tests still explicitly verify that risk review itself is NOT_PERFORMED and execution NOT_REQUESTED.

## Safety/verification
Tests authored but NOT EXECUTED. This is a static contract regression, not runtime proof or a strategy edge. The positive assessment is only a forwarding readiness classification; it does not authorize sizing or trading.
