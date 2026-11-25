"""Fail-closed composition of upstream assessment, sizing and risk guards."""
from __future__ import annotations
from dataclasses import dataclass


@dataclass(frozen=True)
class RiskReviewEnvelope:
    status: str
    reasons: tuple[str, ...]
    assessment_id: str | None
    sizing_status: str
    portfolio_status: str
    daily_guard_status: str
    candidate_volume: str | None
    candidate_risk: str | None
    portfolio_combined_risk: str | None
    daily_loss_fraction: str | None
    execution: str = "NOT_AUTHORIZED"


def _str_decimal(value):
    return str(value) if value is not None else None


def assemble_risk_review_envelope(*, assessment: dict, sizing, portfolio, daily_guard) -> RiskReviewEnvelope:
    reasons=[]
    if assessment.get("classification") != "ASSESSMENT_READY_FOR_RISK_REVIEW" and assessment.get("classification") != "READY":
        reasons.append("ASSESSMENT_NOT_READY")
    if getattr(sizing,"status",None)!="SIZED_CANDIDATE":
        reasons.append("SIZING_NOT_APPROVED")
    if getattr(portfolio,"status",None)!="WITHIN_LIMIT":
        reasons.append("PORTFOLIO_RISK_NOT_WITHIN_LIMIT")
    if getattr(daily_guard,"status",None)!="WITHIN_LIMIT":
        reasons.append("DAILY_LOSS_GUARD_NOT_WITHIN_LIMIT")
    status="RISK_REVIEW_READY" if not reasons else "BLOCKED"
    return RiskReviewEnvelope(status,tuple(sorted(set(reasons))),assessment.get("assessment_id"),
        getattr(sizing,"status","UNKNOWN"),getattr(portfolio,"status","UNKNOWN"),
        getattr(daily_guard,"status","UNKNOWN"),
        _str_decimal(getattr(sizing,"candidate_volume",None)),
        _str_decimal(getattr(sizing,"estimated_loss_at_candidate",None)),
        _str_decimal(getattr(portfolio,"combined_stop_risk",None)),
        _str_decimal(getattr(daily_guard,"loss_fraction",None)))


def risk_review_envelope_to_dict(result: RiskReviewEnvelope) -> dict:
    return {"schema_version":"risk-review-envelope-1","status":result.status,
        "reason_codes":list(result.reasons),"assessment_id":result.assessment_id,
        "sizing_status":result.sizing_status,"portfolio_status":result.portfolio_status,
        "daily_guard_status":result.daily_guard_status,"candidate_volume":result.candidate_volume,
        "candidate_risk":result.candidate_risk,"portfolio_combined_risk":result.portfolio_combined_risk,
        "daily_loss_fraction":result.daily_loss_fraction,"execution":result.execution}
