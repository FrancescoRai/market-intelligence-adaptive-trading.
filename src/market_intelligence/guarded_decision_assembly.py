"""Fail-closed assembly of decision readiness gates; never emits an order."""
from __future__ import annotations
from dataclasses import dataclass


@dataclass(frozen=True)
class GuardedDecisionResult:
    status: str
    reasons: tuple[str, ...]
    assessment_id: str | None
    sizing_proposal_id: str | None
    portfolio_risk_status: str
    account_limits_status: str
    output: str = "NO_ORDER"


def assemble_guarded_decision(*, assessment, sizing, portfolio_risk,
                              account_limits) -> GuardedDecisionResult:
    reasons=[]
    classification=assessment.get("classification") if isinstance(assessment,dict) else None
    aid=assessment.get("assessment_id") if isinstance(assessment,dict) else None
    if classification not in {"ASSESSMENT_READY_FOR_RISK_REVIEW","READY"}:
        reasons.append("MARKET_ASSESSMENT_NOT_READY")
    if getattr(sizing,"status",None)!="SIZED_CANDIDATE":
        reasons.append("CANDIDATE_SIZING_NOT_READY")
    if getattr(portfolio_risk,"status",None)!="WITHIN_LIMIT":
        reasons.append("PORTFOLIO_STOP_RISK_NOT_WITHIN_LIMIT")
    if getattr(account_limits,"status",None)!="WITHIN_LIMIT":
        reasons.append("ACCOUNT_LOSS_LIMITS_NOT_WITHIN_LIMIT")
    status="BLOCKED" if reasons else "READY_FOR_OPERATOR_OR_PAPER_REVIEW"
    return GuardedDecisionResult(status,tuple(sorted(set(reasons))),aid,
        getattr(sizing,"proposal_id",None),getattr(portfolio_risk,"status","UNKNOWN"),
        getattr(account_limits,"status","UNKNOWN"))
