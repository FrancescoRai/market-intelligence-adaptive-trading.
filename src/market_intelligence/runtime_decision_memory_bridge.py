"""Persist risk-constrained runtime shadow assessments into immutable Decision Memory."""
from __future__ import annotations
import hashlib
import json
from pathlib import Path
from .decision_memory import record_decision, load_decision, DecisionMemoryConflict


def _risk_observation(risk_review, market_classification):
    if not isinstance(risk_review, dict):
        return {
            "status": "NOT_ASSESSED",
            "risk_review_ref": None,
            "runtime_status": "NOT_SUPPLIED",
            "reason_codes": [],
            "execution_authorized": False,
        }, False

    raw = risk_review.get("risk_review")
    adapted = risk_review.get("bridge")
    summary = raw.get("risk_review_summary") if isinstance(raw, dict) else None
    inner_bridge = adapted.get("bridge") if isinstance(adapted, dict) else None
    passed = (
        market_classification == "TRADE_CANDIDATE"
        and risk_review.get("status") == "PASS_FOR_SHADOW_REVIEW"
        and risk_review.get("execution_authorized") is False
        and risk_review.get("order_submission_allowed") is False
        and isinstance(raw, dict)
        and raw.get("classification") == "PASS_FOR_RISK_REVIEW"
        and raw.get("execution_authorized") is False
        and isinstance(summary, dict)
        and summary.get("classification") == "PASS_FOR_RISK_REVIEW"
        and not summary.get("blocked_components")
        and isinstance(adapted, dict)
        and adapted.get("status") == "PASS_FOR_SHADOW_REVIEW"
        and adapted.get("execution_authorized") is False
        and isinstance(inner_bridge, dict)
        and inner_bridge.get("status") == "PASS_FOR_SHADOW_REVIEW"
        and inner_bridge.get("execution_authorized") is False
        and inner_bridge.get("order_submission_allowed") is False
    )
    blocked = market_classification == "TRADE_CANDIDATE" and not passed
    payload = {
        "runtime_status": risk_review.get("status"),
        "reason_codes": sorted(str(x) for x in risk_review.get("reason_codes", []) if x is not None),
        "risk_classification": raw.get("classification") if isinstance(raw, dict) else None,
        "risk_summary_classification": summary.get("classification") if isinstance(summary, dict) else None,
        "blocked_components": summary.get("blocked_components", []) if isinstance(summary, dict) else [],
        "bridge_status": adapted.get("status") if isinstance(adapted, dict) else None,
        "bridge_blockers": adapted.get("adapter_blockers", []) if isinstance(adapted, dict) else [],
        "execution_authorized": False,
    }
    reference = "risk-review-" + hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False, default=str).encode("utf-8")
    ).hexdigest()
    observation = {
        "status": "ASSESSED" if passed else "BLOCKED" if blocked else "NOT_ASSESSED",
        "risk_review_ref": reference,
        **payload,
    }
    return observation, blocked


def persist_shadow_assessment(
    root,
    assessment: dict,
    *,
    scenario_bundle: dict,
    context: dict,
    evidence: dict,
    forecasts: dict | None = None,
    risk_review: dict | None = None,
):
    if not all(isinstance(x, dict) for x in (assessment, scenario_bundle, context, evidence)):
        raise ValueError("all inputs must be objects")
    classification = assessment.get("classification")
    mapping = {
        "TRADE_CANDIDATE": "TRADE_CANDIDATE",
        "NO_TRADE": "NO_TRADE",
        "DEFER": "DEFER",
        "BLOCKED": "DEFER",
        "WATCH": "DEFER",
        "REVIEW": "DEFER",
    }
    if classification not in mapping:
        raise ValueError("unsupported shadow classification")
    cutoff = assessment.get("as_of")
    decision_id = assessment.get("decision_id")
    if not isinstance(cutoff, str) or not isinstance(decision_id, str):
        raise ValueError("decision cutoff/id missing")

    risk_assessment, risk_blocked = _risk_observation(risk_review, classification)
    persisted_type = "DEFER" if risk_blocked else mapping[classification]
    scenario_refs = []
    selected = assessment.get("selected_scenario_id")
    if selected:
        scenario_refs = [{"scenario_id": selected, "status": "SELECTED_CONDITIONAL"}]
    elif classification == "NO_TRADE":
        scenario_refs = [
            {"scenario_id": s["scenario_id"], "status": "NOT_SELECTED"}
            for s in scenario_bundle.get("candidates", [])
            if isinstance(s, dict) and isinstance(s.get("scenario_id"), str)
        ]

    forecast_refs = []
    if selected and isinstance(forecasts, dict):
        candidate = next(
            (x for x in scenario_bundle.get("candidates", [])
             if isinstance(x, dict) and x.get("scenario_id") == selected),
            None,
        )
        timeframe = candidate.get("timeframe") if isinstance(candidate, dict) else None
        forecast_refs = [
            {"forecast_id": f["forecast_id"]}
            for f in forecasts.get("forecasts", [])
            if isinstance(f, dict)
            and f.get("timeframe") == timeframe
            and isinstance(f.get("forecast_id"), str)
        ]

    rationale = assessment.get("rationale") or "Runtime shadow assessment persisted."
    if risk_blocked:
        reasons = risk_assessment.get("reason_codes", [])
        suffix = ", ".join(reasons) if reasons else "risk review did not pass"
        rationale = f"{rationale} Candidate deferred by deterministic risk review: {suffix}."
    elif risk_assessment.get("status") == "ASSESSED":
        rationale = f"{rationale} Independent risk review passed for shadow review only."

    record = {
        "decision_id": decision_id,
        "instrument": assessment.get("instrument") or context.get("instrument"),
        "decision_at": cutoff,
        "recorded_at": cutoff,
        "information_cutoff": cutoff,
        "decision_type": persisted_type,
        "decision_source_classification": classification,
        "actor": {"type": "SYSTEM", "id": "runtime-shadow-cycle"},
        "rationale": rationale,
        "scenario_refs": scenario_refs,
        "forecast_refs": forecast_refs,
        "analysis_refs": [],
        "evidence_refs": [],
        "disagreements": {
            "evidence_conflicts": evidence.get("conflicts", []),
            "blockers": assessment.get("blockers", []),
        },
        "risk_assessment": risk_assessment,
        "authorization": {"status": "NOT_REQUESTED"},
        "context_refs": {
            "context_hash": context.get("bundle_hash"),
            "evidence_hash": evidence.get("evidence_hash"),
            "decision_hash": assessment.get("decision_hash"),
            "scenario_bundle_hash": scenario_bundle.get("bundle_hash"),
            "risk_review_ref": risk_assessment.get("risk_review_ref"),
        },
        "limitations": [
            "Persisted shadow classification is observational; no order is submitted or authorized.",
            "A risk-review PASS is only a deterministic shadow-review result, never execution permission.",
            "A blocked or missing candidate risk review is persisted as DEFER.",
        ],
    }
    try:
        path = record_decision(root, record)
        saved = load_decision(root, decision_id)
        return {
            "status": "RECORDED_AND_READ_BACK",
            "decision_id": saved["decision_id"],
            "decision_type": saved["decision_type"],
            "risk_status": saved["risk_assessment"]["status"],
            "path": str(path),
            "record": saved,
        }
    except DecisionMemoryConflict:
        # Append-only memory must never rewrite an earlier assessment when a
        # replay produces a different risk observation for the same decision ID.
        saved = load_decision(root, decision_id)
        return {
            "status": "IMMUTABLE_RECORD_CONFLICT",
            "decision_id": saved["decision_id"],
            "decision_type": saved["decision_type"],
            "risk_status": saved["risk_assessment"]["status"],
            "current_risk_review_ref": risk_assessment.get("risk_review_ref"),
            "current_risk_review_persisted": False,
            "path": None,
            "record": saved,
            "limitations": [
                "An earlier immutable record with this decision ID was retained unchanged.",
                "The current risk observation is not represented as a persisted update.",
            ],
        }
