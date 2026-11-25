"""End-to-end deterministic readiness bundle; review-only, never execution.

This wrapper intentionally accepts explicit component outputs and combines them
without calling brokers, LLMs, or order endpoints. Missing components block.
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Any
from .guarded_decision_assembly import assemble_guarded_decision

@dataclass(frozen=True)
class ReadinessBundle:
    status: str
    blockers: tuple[str, ...]
    assessment_id: str | None
    output: str = "NO_ORDER"
    operator_review_required: bool = True
    trading_authorized: bool = False


def _status(value: Any) -> str:
    if isinstance(value, dict):
        return str(value.get("status", "UNKNOWN"))
    return str(getattr(value, "status", "UNKNOWN"))


def assemble_readiness_bundle(*, assessment, sizing, portfolio_risk, account_limits) -> ReadinessBundle:
    """Join four explicit gate outputs. None or malformed inputs fail closed."""
    missing=[]
    for name,value in (("assessment",assessment),("sizing",sizing),
                       ("portfolio_risk",portfolio_risk),("account_limits",account_limits)):
        if value is None:
            missing.append(f"{name.upper()}_MISSING")
    if missing:
        return ReadinessBundle("BLOCKED",tuple(sorted(missing)),None)
    try:
        assembled=assemble_guarded_decision(assessment=assessment,sizing=sizing,
            portfolio_risk=portfolio_risk,account_limits=account_limits)
    except Exception:
        return ReadinessBundle("BLOCKED",("ASSEMBLY_ERROR",),None)
    blockers=list(assembled.reasons)
    if assembled.status != "READY_FOR_OPERATOR_OR_PAPER_REVIEW":
        status="BLOCKED"
    else:
        status="READY_FOR_OPERATOR_OR_PAPER_REVIEW"
    assessment_id=assessment.get("assessment_id") if isinstance(assessment,dict) else None
    return ReadinessBundle(status,tuple(sorted(set(blockers))),assessment_id)
