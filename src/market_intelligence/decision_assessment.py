"""Source-agnostic decision assessment bridge (A-089).

This deterministic layer checks whether a configured scenario is sufficiently
well-defined and causally supported to be forwarded to a separate risk review.
It is not a signal, risk approval, order, or execution interface.
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json


ASSESSMENT_SCHEMA = "decision-assessment/0.1.0"
READY = "ASSESSMENT_READY_FOR_RISK_REVIEW"
BLOCKED = "ASSESSMENT_BLOCKED"
REVIEW = "REQUIRES_OPERATOR_REVIEW"
NO_ACTION = "NO_ACTION"


def _ts(value, field):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be timezone-aware ISO-8601")
    try:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{field} is invalid") from exc
    if dt.tzinfo is None or dt.utcoffset() is None:
        raise ValueError(f"{field} must include timezone")
    return dt.astimezone(timezone.utc)


def _hash(payload):
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False, allow_nan=False).encode()
    return hashlib.sha256(raw).hexdigest()


def assess_decision_context(context: dict) -> dict:
    """Assess one frozen briefing/scenario envelope; fail closed on ambiguity."""
    if not isinstance(context, dict):
        raise ValueError("context must be an object")
    instrument = context.get("instrument")
    cutoff_raw = context.get("as_of")
    briefing = context.get("briefing")
    scenarios = context.get("scenarios")
    evidence = context.get("evidence_refs", [])
    if not isinstance(instrument, str) or not instrument.strip():
        raise ValueError("instrument is required")
    cutoff = _ts(cutoff_raw, "as_of")
    if not isinstance(briefing, dict):
        raise ValueError("briefing must be an object snapshot")
    if not isinstance(scenarios, list) or not isinstance(evidence, list):
        raise ValueError("scenarios and evidence_refs must be lists")

    reasons = []
    checks = []
    def check(name, ok, detail):
        checks.append({"check": name, "status": "PASS" if ok else "FAIL", "detail": detail})
        if not ok:
            reasons.append(detail)

    check("identity", briefing.get("instrument") == instrument and briefing.get("as_of") == cutoff_raw,
          "Briefing instrument/cutoff mismatch")
    gates = briefing.get("review_gates")
    completeness = briefing.get("context_completeness")
    check("briefing_completeness", completeness == "CONTEXT_REVIEWABLE" and isinstance(gates, list),
          "Briefing is incomplete or not reviewable")
    gate_failures = []
    if isinstance(gates, list):
        for gate in gates:
            if not isinstance(gate, dict) or gate.get("status") not in {
                "AVAILABLE", "NO_CONFLICT", "NO_REVIEW_FLAGS", "CONSISTENT_DIRECTIONAL_EVIDENCE", "CONFIGURED"
            }:
                gate_failures.append(gate.get("id", "INVALID_GATE") if isinstance(gate, dict) else "INVALID_GATE")
    else:
        gate_failures.append("MISSING_GATES")
    check("review_gates", not gate_failures, "Unresolved briefing gates: " + ", ".join(map(str, gate_failures)))

    evidence_ids = set()
    evidence_valid = True
    for item in evidence:
        if not isinstance(item, dict) or not isinstance(item.get("ref_id"), str):
            evidence_valid = False
            continue
        if item["ref_id"] in evidence_ids:
            evidence_valid = False
        evidence_ids.add(item["ref_id"])
        try:
            if _ts(item.get("available_at"), "evidence.available_at") > cutoff:
                evidence_valid = False
        except ValueError:
            evidence_valid = False
    check("causal_evidence", evidence_valid, "Evidence references invalid, duplicated, or after cutoff")

    allowed_statuses = {"ACTIVE", "WATCH", "WAITING", "INVALIDATED", "INSUFFICIENT_DATA", "NOT_CONFIGURED"}
    active = [s for s in scenarios if isinstance(s, dict) and s.get("status") == "ACTIVE"]
    malformed = any(
        not isinstance(s, dict) or s.get("status") not in allowed_statuses
        for s in scenarios
    )
    if len(active) > 1:
        classification = REVIEW
        reasons.append("Multiple ACTIVE scenarios require operator review")
    elif malformed:
        classification = REVIEW
        reasons.append("Scenario input contains malformed or unsupported entries")
    elif not active:
        # A lack of an active setup is NO_ACTION only when the context itself
        # passed the upstream identity, completeness, gate and causality checks.
        classification = BLOCKED if reasons else NO_ACTION
        reasons.append("No ACTIVE configured scenario")
    else:
        scenario = active[0]
        sid = scenario.get("scenario_id")
        trigger = scenario.get("trigger_definitions") or scenario.get("trigger_evaluations")
        invalidation = scenario.get("invalidation_definitions") or scenario.get("invalidation_evaluations")
        horizon = scenario.get("horizon_minutes")
        coverage = scenario.get("coverage", {})
        has_missing = isinstance(coverage, dict) and bool(coverage.get("missing_sources") or coverage.get("missing_timeframes"))
        scenario_ok = bool(sid and trigger and invalidation and isinstance(horizon, int) and not isinstance(horizon, bool) and horizon > 0 and not has_missing)
        check("scenario_definition", scenario_ok,
              "Active scenario lacks ID, trigger, invalidation, bounded horizon, or adequate coverage")
        if not scenario_ok:
            classification = BLOCKED
        elif reasons:
            classification = BLOCKED
        else:
            classification = READY

    # Keep the final precedence explicit: malformed/multiple scenarios require
    # review; otherwise any failed context check blocks even when no setup is active.
    if len(active) > 1 or malformed:
        classification = REVIEW
    # The no-active branch above already distinguished a clean NO_ACTION from
    # a failed upstream context. Do not reclassify the explanatory
    # "No ACTIVE configured scenario" reason as a context failure here.

    payload = {
        "schema_version": ASSESSMENT_SCHEMA,
        "instrument": instrument.strip().upper(),
        "as_of": cutoff.isoformat().replace("+00:00", "Z"),
        "classification": classification,
        "scenario_id": active[0].get("scenario_id") if len(active) == 1 else None,
        "checks": checks,
        "reasons": list(dict.fromkeys(reasons)),
        "evidence_ref_ids": sorted(evidence_ids),
        "briefing_hash": _hash(briefing),
        "input_hash": _hash({"instrument": instrument, "as_of": cutoff_raw, "briefing": briefing,
                             "scenarios": scenarios, "evidence_refs": evidence}),
        "risk_review": "NOT_PERFORMED",
        "execution": "NOT_REQUESTED",
        "limitations": [
            "Assessment readiness is not risk approval or permission to trade.",
            "No sizing, probability, score, order, or execution is produced.",
            "Scenario and evidence correctness depend on their upstream contracts.",
        ],
    }
    payload["assessment_id"] = "da_" + payload["input_hash"][:32]
    return payload
