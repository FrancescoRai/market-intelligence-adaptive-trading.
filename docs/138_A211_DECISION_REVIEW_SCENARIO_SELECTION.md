# A-211 — Ambiguous active-scenario selection

## Problem
The deterministic Decision Review previously treated any ACTIVE scenario as sufficient for scenario validity. Where multiple alternatives were simultaneously ACTIVE, the review could pass the scenario gate without identifying which scenario was the basis for the assessment.

## Change
- Added optional `selected_scenario_id` to `build_decision_review`.
- Exactly one ACTIVE scenario is selected implicitly for backward compatibility.
- Multiple ACTIVE scenarios require an explicit selection; otherwise the gate fails closed.
- An explicit ID must match an ACTIVE evaluated scenario; otherwise a blocker is emitted.
- The selected scenario is exposed in the review output. Active IDs remain available for diagnostics.
- Scenario validity in the gate now depends on a resolved selection and snapshot integrity, not merely on the existence of any ACTIVE scenario.

## Safety boundary
This is review selection, not a probability ranking, risk approval, order approval or execution authorization. Risk sizing remains a deterministic separate assessment and the review remains non-authorizing.

## Tests
Regression tests added for multiple-active ambiguity, explicit selection and selection of a non-active/missing ID. Tests have not been executed in this environment.

## Commit
Runtime: `14335742c224d52830c4b6f35a008d8dcd6b6981`  
Tests: `bbd8d457b43716917944a3c96dbfd8715e72de66`
