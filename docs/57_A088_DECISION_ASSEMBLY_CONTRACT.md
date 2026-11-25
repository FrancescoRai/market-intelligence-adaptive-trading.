# A-088 — Decision Assembly contract (source-agnostic)

## Purpose
Define the bridge from the existing intelligence/scenario context to an auditable decision assessment. This contract is preparatory and does not implement a trade signal, position sizing, risk approval, or execution.

## Input envelope
- instrument and analysis cutoff (timezone-aware)
- immutable Market Briefing snapshot and its schema/version
- scenario evaluation records with IDs, status, trigger/invalidation details, horizon and coverage
- evidence references and availability cutoff
- optional account/instrument/risk snapshots, which are never inferred

## Output classifications
- `NO_ACTION`: no active actionable scenario is configured or present
- `ASSESSMENT_BLOCKED`: missing/invalid context, causal coverage, or conflicting scenarios
- `ASSESSMENT_READY_FOR_RISK_REVIEW`: a scenario assessment passes context gates; this is not permission to trade
- `REQUIRES_OPERATOR_REVIEW`: ambiguities or conflicts remain

## Minimum mandatory checks
1. instrument and cutoff identity consistency;
2. all evidence available by cutoff, no future references;
3. Market Briefing context completeness and gate results;
4. scenario is explicitly configured and status is ACTIVE;
5. explicit trigger conditions and invalidation reference exist; absence is not interpreted as a favourable condition;
6. scenario horizon is explicit and bounded;
7. conflicting active scenarios or timeframe conflict block automatic advancement;
8. source/evidence lineage retained; no unsupported probability or score;
9. no size/order fields are generated at this stage;
10. Risk Engine remains a separate later contract and can veto any candidate.

## Non-goals and boundaries
No methodology predicates are invented; no Pine adapter, directional vote, confluence score, ranking, forecast probability, expected return, order or execution request. This document only specifies a transparent assessment bridge for future implementation after contract review.

## Acceptance criteria for later implementation
Deterministic output; stable IDs and schema version; tests for every block condition; causal cutoff; immutable evidence references; explicit reasons; round-trip JSON; documented limitations. Tests must remain unexecuted under the current repository rule.

## Dependency
Review existing scenario output shape, Decision Memory, forecast ledger and risk contracts before coding. The Pine pre-adapter gate remains open.
