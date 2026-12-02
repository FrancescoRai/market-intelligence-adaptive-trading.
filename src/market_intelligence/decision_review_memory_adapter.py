"""Decision Review -> append-only Decision Memory adapter.

This adapter records a deterministic review observation, not an order or authorization.
"""
from __future__ import annotations
import hashlib
import json
from datetime import datetime, timezone
from .decision_memory import record_decision


def _utc(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("timestamp must be non-empty ISO-8601")
    parsed=datetime.fromisoformat(value.strip().replace("Z","+00:00"))
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("review timestamp must include timezone")
    return parsed.astimezone(timezone.utc).isoformat().replace("+00:00","Z")


def build_memory_record(review: dict, *, recorded_at: str, actor_id: str="decision-review-adapter",
                       analysis_refs: list | None=None, context_refs: dict | None=None, forecast_refs: list | None=None) -> dict:
    if not isinstance(review,dict): raise ValueError("review must be an object")
    gate=review.get("gate")
    if not isinstance(gate,dict) or gate.get("decision") not in {"NO_TRADE","ELIGIBLE_FOR_REVIEW"}:
        raise ValueError("review requires supported gate decision")
    instrument=review.get("instrument")
    if not isinstance(instrument,str) or not instrument.strip(): raise ValueError("review instrument required")
    cutoff=_utc(review.get("as_of"))
    recorded=_utc(recorded_at)
    if recorded < cutoff: raise ValueError("recorded_at cannot precede review cutoff")
    scenario_eval=review.get("scenario_evaluation") or {}
    scenarios=scenario_eval.get("scenarios",[]) if isinstance(scenario_eval,dict) else []
    if not isinstance(scenarios,list): raise ValueError("scenario list malformed")
    scenario_refs=[{"scenario_id":s["scenario_id"],"status":s.get("status","UNKNOWN")} for s in scenarios
                   if isinstance(s,dict) and isinstance(s.get("scenario_id"),str)]
    selected=review.get("selected_scenario")
    if selected and isinstance(selected,dict) and selected.get("scenario_id"):
        rationale=f"Selected scenario {selected['scenario_id']} review; gate={gate['decision']}."
    else: rationale=f"Decision Review gate={gate['decision']}; no selected scenario."
    blockers=gate.get("blockers",[])
    if not isinstance(blockers,list): blockers=[str(blockers)]
    risk=review.get("risk_sizing")
    risk_status="ASSESSED" if isinstance(risk,dict) else ("BLOCKED" if gate["decision"]=="NO_TRADE" else "NOT_ASSESSED")
    decision_type="NO_TRADE" if gate["decision"]=="NO_TRADE" else "DEFER"
    seed=json.dumps({"instrument":instrument.upper(),"cutoff":cutoff,"gate":gate["decision"],
                     "selected":selected.get("scenario_id") if isinstance(selected,dict) else None,
                     "blockers":blockers,"scenario_refs":scenario_refs,
                     "directional_conflict":bool(review.get("directional_conflict"))},sort_keys=True,separators=(",",":"))
    decision_id="review-"+hashlib.sha256(seed.encode()).hexdigest()[:32]
    evidence=[]
    graph=scenario_eval.get("evidence_graph",{}) if isinstance(scenario_eval,dict) else {}
    nodes=graph.get("nodes",[]) if isinstance(graph,dict) else []
    matched=set()
    # Memory attribution is scoped to the chosen scenario when one exists.
    selected_id = selected.get("scenario_id") if isinstance(selected,dict) else None
    selected_evaluation = next(
        (scenario for scenario in scenarios
         if isinstance(scenario,dict) and scenario.get("scenario_id") == selected_id),
        None,
    )
    scoped=([selected_evaluation] if selected_evaluation is not None else [selected]) if selected_id else scenarios
    for s in scoped:
        if not isinstance(s,dict): continue
        for group in ("trigger_evaluations","invalidation_evaluations"):
            for rule in s.get(group,[]) or []:
                if isinstance(rule,dict):
                    matched.update(x for x in rule.get("matched_node_ids",[]) if isinstance(x,str))
    node_map={n.get("node_id"):n for n in nodes if isinstance(n,dict)}
    for nid in sorted(matched):
        n=node_map.get(nid)
        if n and n.get("available_at"):
            evidence.append({"ref_id":nid,"available_at":n["available_at"],"source":n.get("source_collection","scenario-evidence")})
    # Deduplicate refs and preserve PIT timestamps; invalid refs will be rejected by validator.
    evidence=list({item["ref_id"]:item for item in evidence}.values())
    record={"schema_version":"decision-record/0.1.0","decision_id":decision_id,
      "instrument":instrument.strip().upper(),"decision_at":cutoff,"recorded_at":recorded,
      "information_cutoff":cutoff,"decision_type":decision_type,
      "actor":{"type":"SYSTEM","id":actor_id},
      "rationale":rationale+" Blockers: "+("; ".join(str(x) for x in blockers) if blockers else "none"),
      "scenario_refs":scenario_refs,"forecast_refs":forecast_refs or [],"analysis_refs":analysis_refs or [],
      "evidence_refs":evidence,"disagreements":{"directional_conflict":bool(review.get("directional_conflict")),
      "active_scenario_ids":review.get("active_scenario_ids",[])},
      "risk_assessment":{"status":risk_status,"review_risk_sizing":risk},
      "authorization":{"status":"NOT_REQUESTED"},
      "context_refs":{"review_schema_version":review.get("schema_version"),**(context_refs or {})},
      "limitations":["Review-to-memory adapter is observational only; it does not authorize, place or reconcile trades."]}
    return record


def record_review(root, review: dict, *, recorded_at: str, forecast_root=None, **kwargs):
    record=build_memory_record(review,recorded_at=recorded_at,**kwargs)
    return record_decision(root,record,forecast_root=forecast_root),record
