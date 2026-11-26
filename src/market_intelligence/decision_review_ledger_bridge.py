"""Bridge Decision Review snapshots into immutable forecast/no-trade ledger records."""
from __future__ import annotations

from datetime import datetime, timezone
from .forecast_ledger import record_forecast


def _utc(value, field):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a timezone-aware ISO timestamp")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{field} must be valid ISO timestamp") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{field} must include timezone")
    return parsed.astimezone(timezone.utc)


def build_ledger_record_from_review(review: dict, *, forecast_id: str, model_version: str,
    timeframe: str, horizon_start_at: str, horizon_end_at: str, evaluation: dict,
    scenario_id: str | None = None, evidence_refs: list[dict] | None = None) -> dict:
    """Build a validated ledger candidate; never grants trade authorization."""
    if not isinstance(review, dict) or not isinstance(review.get("gate"), dict):
        raise ValueError("review must contain a gate")
    gate=review["gate"]; decision=gate.get("decision")
    if decision not in {"NO_TRADE","ELIGIBLE_FOR_REVIEW"}:
        raise ValueError("unsupported review decision")
    cutoff=_utc(review.get("as_of"),"review.as_of")
    start=_utc(horizon_start_at,"horizon_start_at"); end=_utc(horizon_end_at,"horizon_end_at")
    if start < cutoff or end <= start:
        raise ValueError("forecast horizon must start at/after cutoff and end after start")
    instrument=review.get("instrument")
    if not isinstance(instrument,str) or not instrument.strip():
        raise ValueError("review instrument required")
    if not isinstance(forecast_id,str) or not forecast_id.strip():
        raise ValueError("forecast_id required")
    if not isinstance(model_version,str) or not model_version.strip():
        raise ValueError("model_version required")
    if not isinstance(timeframe,str) or not timeframe.strip():
        raise ValueError("timeframe required")
    if not isinstance(evaluation,dict) or evaluation.get("timeframe","").upper()!=timeframe.upper():
        raise ValueError("evaluation timeframe must match bridge timeframe")
    snapshot=review.get("snapshot_integrity")
    if decision=="ELIGIBLE_FOR_REVIEW" and (not isinstance(snapshot,dict) or snapshot.get("valid") is not True):
        raise ValueError("eligible review requires a valid snapshot integrity result")
    scenario_eval=review.get("scenario_evaluation")
    if not isinstance(scenario_eval,dict): scenario_eval={}
    scenarios=scenario_eval.get("scenarios",[])
    if not isinstance(scenarios,list): raise ValueError("scenario_evaluation.scenarios must be a list")
    active=[s for s in scenarios if isinstance(s,dict) and s.get("status")=="ACTIVE"]
    chosen=None
    if decision=="ELIGIBLE_FOR_REVIEW":
        if not active: raise ValueError("eligible review requires active scenario")
        if scenario_id is None:
            if len(active)!=1: raise ValueError("scenario_id required when multiple active scenarios exist")
            chosen=active[0]
        else:
            chosen=next((s for s in active if s.get("scenario_id")==scenario_id),None)
            if chosen is None: raise ValueError("scenario_id is not among active evaluated scenarios")
        for field in ("scenario_id","hypothesis"):
            if not isinstance(chosen.get(field),str) or not chosen[field].strip():
                raise ValueError(f"selected scenario requires {field}")
    refs=[]
    nodes=scenario_eval.get("evidence_graph",{}).get("nodes",[]) if isinstance(scenario_eval.get("evidence_graph"),dict) else []
    nodes_by_id={n.get("node_id"):n for n in nodes if isinstance(n,dict) and isinstance(n.get("node_id"),str)}
    if chosen:
        matched=set()
        for rule in chosen.get("trigger_evaluations",[]):
            if isinstance(rule,dict) and isinstance(rule.get("matched_node_ids"),list):
                matched.update(x for x in rule["matched_node_ids"] if isinstance(x,str))
        for node_id in sorted(matched):
            node=nodes_by_id.get(node_id)
            if node and node.get("available_at"): refs.append({"evidence_id":node_id,"available_at":node["available_at"]})
    if evidence_refs is not None:
        if not isinstance(evidence_refs,list) or not all(isinstance(x,dict) for x in evidence_refs):
            raise ValueError("evidence_refs must be a list of objects")
        refs=list(evidence_refs)
    # Enforce point-in-time provenance for evaluator-derived and caller-supplied refs.
    seen_evidence=set()
    for ref in refs:
        if not isinstance(ref,dict):
            raise ValueError("evidence ref must be an object")
        evidence_id=ref.get("evidence_id")
        available_at=ref.get("available_at")
        if not isinstance(evidence_id,str) or not evidence_id.strip():
            raise ValueError("evidence ref requires non-empty evidence_id")
        if evidence_id in seen_evidence:
            raise ValueError("duplicate evidence_id in refs")
        seen_evidence.add(evidence_id)
        evidence_time=_utc(available_at,"evidence_ref.available_at")
        if evidence_time > cutoff:
            raise ValueError("evidence ref available_at is after review cutoff")
    blockers=gate.get("blockers",[])
    if decision=="NO_TRADE":
        if isinstance(blockers,str): reason=blockers.strip()
        elif isinstance(blockers,list): reason="; ".join(str(x) for x in blockers if x is not None)
        else: reason="Review returned NO_TRADE (malformed blockers)"
        reason=reason or "Review returned NO_TRADE"
    base={"forecast_id":forecast_id,"record_type":"NO_TRADE" if decision=="NO_TRADE" else "FORECAST",
      "instrument":instrument.strip().upper(),"timeframe":timeframe.strip().upper(),
      "issued_at":review["as_of"],"information_cutoff":review["as_of"],
      "horizon_start_at":horizon_start_at,"horizon_end_at":horizon_end_at,
      "model_version":model_version,"evaluation":evaluation,"evidence_refs":refs,
      "limitations":["Decision Review bridge creates a record only; no trade authorization or execution is implied."]}
    if chosen:
        base["scenario"]={"scenario_id":chosen["scenario_id"],"hypothesis":chosen["hypothesis"],
          "statement":chosen.get("title") or chosen["scenario_id"],
          "trigger":chosen.get("trigger_evaluations") or [{"status":"ACTIVE","matched_evidence_refs":refs}],
          "invalidation":chosen.get("invalidation_evaluations") or [{"status":"NOT_DEFINED_IN_EVALUATOR"}]}
    else:
        base["no_trade_reason"]=reason;base["scenario"]=None
    return base


def persist_review_record(root, review: dict, **kwargs):
    return record_forecast(root,build_ledger_record_from_review(review,**kwargs))
