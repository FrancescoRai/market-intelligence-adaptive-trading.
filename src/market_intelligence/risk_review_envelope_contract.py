"""Canonical validation of review-only candidate risk envelopes."""
from __future__ import annotations

REQUIRED_COMPONENTS=("sizing","portfolio_exposure","circuit_breaker","risk_reference_store")

def validate_risk_review_envelope(envelope:dict)->dict:
    reasons=[]
    if not isinstance(envelope,dict):return {"status":"BLOCKED","reason_codes":["RISK_ENVELOPE_NOT_OBJECT"],"execution_authorized":False}
    if envelope.get("execution_authorized") is not False:reasons.append("RISK_ENVELOPE_EXECUTION_FLAG_INVALID")
    if envelope.get("classification") not in {"BLOCKED","PASS_FOR_RISK_REVIEW"}:reasons.append("RISK_ENVELOPE_CLASSIFICATION_INVALID")
    summary=envelope.get("risk_review_summary")
    if not isinstance(summary,dict):reasons.append("RISK_ENVELOPE_SUMMARY_MISSING")
    else:
        statuses=summary.get("component_statuses")
        if not isinstance(statuses,dict):reasons.append("RISK_ENVELOPE_COMPONENT_STATUS_INVALID")
        else:
            for key in REQUIRED_COMPONENTS:
                if key not in statuses:reasons.append("RISK_ENVELOPE_REQUIRED_COMPONENT_MISSING")
        if summary.get("execution_authorized") is not False:reasons.append("RISK_ENVELOPE_SUMMARY_EXECUTION_FLAG_INVALID")
        if summary.get("classification")!=envelope.get("classification"):reasons.append("RISK_ENVELOPE_CLASSIFICATION_MISMATCH")
    if envelope.get("classification")=="PASS_FOR_RISK_REVIEW" and reasons:reasons.append("RISK_ENVELOPE_PASS_WITH_INVALID_STRUCTURE")
    return {"status":"BLOCKED" if reasons else "VALID_REVIEW_ENVELOPE","reason_codes":sorted(set(reasons)),"execution_authorized":False}
