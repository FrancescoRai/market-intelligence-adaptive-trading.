"""Bridge from frozen Market Reviews to explicitly configured forecast ledger records.

No forecasts are inferred from indicators: templates must predeclare the outcome
metric and statement/invalidation wording. Only a single ready ACTIVE scenario
can be frozen; this is still not risk approval or execution.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path

from .forecast_ledger import record_forecast


def _utc(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("timestamp must be timezone-aware")
    return parsed.astimezone(timezone.utc)


def _canonical_hash(payload: dict) -> str:
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def freeze_review_forecast(review: dict, template: dict, ledger_root: str | Path) -> dict:
    """Freeze one forecast from an eligible review and explicit reviewed template."""
    if not isinstance(review, dict) or not isinstance(template, dict):
        raise ValueError("review and template must be objects")
    assessment = review.get("decision_assessment")
    if not isinstance(assessment, dict) or assessment.get("classification") != "ASSESSMENT_READY_FOR_RISK_REVIEW":
        raise ValueError("review is not assessment-ready; forecast freeze blocked")
    coverage = review.get("coverage_integrity")
    if not isinstance(coverage, dict) or coverage.get("status") != "COVERAGE_REPORTED":
        raise ValueError("review coverage integrity is not clean; forecast freeze blocked")
    scenarios = review.get("scenarios")
    if not isinstance(scenarios, list):
        raise ValueError("review scenarios must be a list")
    active = [item for item in scenarios if isinstance(item, dict) and item.get("status") == "ACTIVE"]
    if len(active) != 1:
        raise ValueError("forecast freeze requires exactly one ACTIVE scenario")
    scenario = active[0]
    sid = scenario.get("scenario_id")
    if template.get("scenario_id") != sid:
        raise ValueError("template scenario_id must match the ACTIVE review scenario")
    instrument = review.get("instrument")
    timeframe = template.get("timeframe")
    model_version = template.get("model_version")
    horizon_minutes = template.get("horizon_minutes")
    statement = template.get("statement")
    trigger = template.get("trigger")
    invalidation = template.get("invalidation")
    evaluation = template.get("evaluation")
    if not all(isinstance(x, str) and x.strip() for x in (instrument, timeframe, model_version, statement)):
        raise ValueError("instrument, timeframe, model_version and statement must be non-empty strings")
    if not isinstance(horizon_minutes, int) or isinstance(horizon_minutes, bool) or horizon_minutes <= 0:
        raise ValueError("horizon_minutes must be a positive integer")
    if not trigger or not invalidation:
        raise ValueError("template must explicitly define trigger and invalidation")
    if not isinstance(evaluation, dict):
        raise ValueError("template must provide an explicit frozen evaluation rule")
    cutoff = _utc(review.get("as_of"))
    issued = _utc(template.get("issued_at", review["as_of"]))
    if issued < cutoff:
        raise ValueError("issued_at cannot precede review cutoff")
    start = _utc(template.get("horizon_start_at", issued.isoformat()))
    end = _utc(template.get("horizon_end_at", (start + timedelta(minutes=horizon_minutes)).isoformat()))
    if start < issued or end <= start:
        raise ValueError("invalid forecast horizon boundaries")
    refs = []
    for item in review.get("evidence_bundles", []):
        if not isinstance(item, dict):
            continue
        for ref in item.get("evidence_refs", []):
            if isinstance(ref, dict) and isinstance(ref.get("ref_id"), str) and isinstance(ref.get("available_at"), str):
                refs.append({"evidence_id": ref["ref_id"], "available_at": ref["available_at"]})
    # Deduplicate by ID; the ledger validator enforces causal availability.
    unique_refs = {}
    for ref in refs:
        unique_refs[ref["evidence_id"]] = ref
    evidence_refs = list(unique_refs.values())
    identity = _canonical_hash({"review_id": review.get("review_id"), "scenario_id": sid, "template": template})
    record = {
        "schema_version": "forecast-record/0.1.0",
        "forecast_id": "fc_" + identity[:32],
        "record_type": "FORECAST",
        "instrument": instrument,
        "timeframe": timeframe,
        "model_version": model_version,
        "information_cutoff": cutoff.isoformat().replace("+00:00", "Z"),
        "issued_at": issued.isoformat().replace("+00:00", "Z"),
        "horizon_start_at": start.isoformat().replace("+00:00", "Z"),
        "horizon_end_at": end.isoformat().replace("+00:00", "Z"),
        "scenario": {
            "scenario_id": sid,
            "hypothesis": scenario.get("hypothesis"),
            "statement": statement,
            "trigger": trigger,
            "invalidation": invalidation,
        },
        "evaluation": evaluation,
        "evidence_refs": evidence_refs,
        "context_refs": [{"review_id": review.get("review_id"), "input_fingerprint": review.get("input_fingerprint")}],
        "methodology_versions": template.get("methodology_versions", {}),
        "assumptions": template.get("assumptions", []),
        "limitations": ["Frozen from a deterministic Market Review and explicit template; not risk approval or execution authorization."],
    }
    path = record_forecast(ledger_root, record)
    return {"status": "FROZEN", "forecast_id": record["forecast_id"], "path": str(path), "review_id": review.get("review_id"), "risk_review": "NOT_PERFORMED", "execution": "NOT_REQUESTED"}
