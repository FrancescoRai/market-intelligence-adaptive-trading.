# A-089 — Decision Assessment bridge

A-089 implements the source-agnostic deterministic assessment function in `src/market_intelligence/decision_assessment.py`. It consumes a frozen briefing, scenario evaluations and evidence references; checks identity/cutoff, briefing review gates, evidence availability and explicit scenario structure; and returns one of NO_ACTION, ASSESSMENT_BLOCKED, REQUIRES_OPERATOR_REVIEW or ASSESSMENT_READY_FOR_RISK_REVIEW.

The output is hashed and deterministic for the same input. It is not a risk approval, trade signal, probability, sizing, order or execution. Multiple ACTIVE scenarios fail closed to operator review. Evidence after cutoff blocks readiness. No methodology-specific predicates are introduced; the Pine adapter gate remains open.

Tests authored in `tests/test_decision_assessment.py` (6 cases); **not executed**. No CLI/runtime/MT5 verification.

Static review limitation: this first bridge assumes a normalized envelope supplied by the caller. CLI wiring, contract-level gate normalization and risk snapshot linkage are follow-on integration work.
