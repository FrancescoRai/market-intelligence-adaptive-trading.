"""Strict completeness gate from deterministic risk review to shadow review packets."""
from __future__ import annotations
from .decision_risk_bridge import build_decision_risk_bridge


REQUIRED_SHADOW_COMPONENTS = {
    "sizing": {"SIZED_CANDIDATE"},
    "portfolio_exposure": {"PASS_FOR_RISK_REVIEW"},
    "account_state": {"PASS_ACCOUNT_STATE_REVIEW"},
    "daily_loss": {"PASS_DAILY_LOSS_REVIEW"},
    "drawdown": {"PASS_DRAWDOWN_REVIEW"},
    "transaction_cost": {"PASS_TRANSACTION_COST_REVIEW"},
    "aggregate_stop_risk": {"PASS_FOR_RISK_REVIEW"},
    "projected_margin": {"PASS_FOR_RISK_REVIEW"},
    "risk_configuration_profile": {"PASS_PROFILE_REVIEW"},
    "circuit_breaker": {"CLOSED"},
    "risk_reference_store": {"PASS_FOR_RISK_REVIEW"},
}


def _risk_completeness_review(risk_review):
    summary = risk_review.get("risk_review_summary")
    statuses = summary.get("component_statuses") if isinstance(summary, dict) else None
    status_map_missing = not isinstance(statuses, dict)
    statuses = statuses if isinstance(statuses, dict) else {}
    missing_or_blocked = []
    for name, allowed in REQUIRED_SHADOW_COMPONENTS.items():
        current = statuses.get(name)
        if current not in allowed:
            if status_map_missing:
                reason = "RISK_COMPONENT_STATUS_MAP_MISSING"
            elif current in (None, "NOT_CONFIGURED"):
                reason = "RISK_REQUIRED_COMPONENT_NOT_CONFIGURED"
            else:
                reason = "RISK_REQUIRED_COMPONENT_NOT_PASS"
            missing_or_blocked.append({
                "component": name,
                "status": current or "MISSING",
                "expected_statuses": sorted(allowed),
                "reason_code": reason,
            })
    return {
        "status": "BLOCKED" if missing_or_blocked else "PASS",
        "required_components": sorted(REQUIRED_SHADOW_COMPONENTS),
        "required_component_statuses": {
            name: sorted(allowed)
            for name, allowed in sorted(REQUIRED_SHADOW_COMPONENTS.items())
        },
        "missing_or_blocked": missing_or_blocked,
        "reason_codes": sorted({
            item["reason_code"] + ":" + item["component"]
            for item in missing_or_blocked
        }),
    }


def adapt_risk_review(*, decision: dict, risk_review: dict, as_of: str) -> dict:
    if not isinstance(decision, dict) or not isinstance(risk_review, dict):
        raise ValueError("decision and risk_review must be objects")
    required = ("classification", "risk_review_summary", "execution_authorized", "envelope_validation")
    missing = [key for key in required if key not in risk_review]
    blockers = []
    if missing:
        blockers.extend("RISK_FIELD_MISSING:" + key for key in missing)
    summary = risk_review.get("risk_review_summary")
    if not isinstance(summary, dict):
        blockers.append("RISK_SUMMARY_NOT_OBJECT")
    if risk_review.get("classification") != "PASS_FOR_RISK_REVIEW":
        blockers.append("RISK_CLASSIFICATION_NOT_PASS")
    if isinstance(summary, dict):
        if summary.get("classification") != "PASS_FOR_RISK_REVIEW":
            blockers.append("RISK_SUMMARY_CLASSIFICATION_NOT_PASS")
        if summary.get("blocked_components"):
            blockers.append("RISK_SUMMARY_HAS_BLOCKED_COMPONENTS")
        if summary.get("execution_authorized") is not False:
            blockers.append("RISK_SUMMARY_EXECUTION_FLAG_NOT_FALSE")
    if risk_review.get("execution_authorized") is not False:
        blockers.append("RISK_EXECUTION_FLAG_NOT_FALSE")

    envelope = risk_review.get("envelope_validation")
    if not isinstance(envelope, dict) or envelope.get("status") != "VALID_REVIEW_ENVELOPE":
        blockers.append("RISK_REVIEW_ENVELOPE_NOT_VALID")

    completeness = _risk_completeness_review(risk_review)
    blockers.extend(completeness["reason_codes"])

    bridge_decision = {
        **decision,
        "decision_type": decision.get("decision_type") or decision.get("classification"),
    }
    bridge = build_decision_risk_bridge(
        decision=bridge_decision,
        risk_review=risk_review,
        as_of=as_of,
    )
    status = (
        "BLOCKED"
        if blockers or completeness["status"] != "PASS" or bridge.get("status") == "BLOCKED"
        else "PASS_FOR_SHADOW_REVIEW"
    )
    return {
        "schema_version": "risk-pipeline-adapter/0.2.0",
        "decision_id": decision.get("decision_id"),
        "bridge": bridge,
        "risk_completeness_review": completeness,
        "adapter_blockers": sorted(set(blockers)),
        "status": status,
        "execution_authorized": False,
        "order_submission_allowed": False,
        "limitations": [
            "The adapter does not independently calculate risk; it requires an explicitly completed deterministic risk review.",
            "A shadow pass requires the baseline component set and a valid risk review envelope.",
            "Context-dependent FX, broker, correlation and other controls remain subject to the approved risk profile.",
            "A pass is shadow-review-only and never grants order or execution permission.",
        ],
    }
