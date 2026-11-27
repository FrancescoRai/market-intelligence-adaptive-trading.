"""Persist runtime shadow assessments into immutable Decision Memory."""
from __future__ import annotations
from pathlib import Path
from .decision_memory import record_decision, load_decision

def persist_shadow_assessment(root, assessment:dict, *, scenario_bundle:dict, context:dict, evidence:dict, forecasts:dict|None=None):
    if not all(isinstance(x,dict) for x in (assessment,scenario_bundle,context,evidence)):
        raise ValueError("all inputs must be objects")
    classification=assessment.get("classification")
    mapping={"TRADE_CANDIDATE":"TRADE_CANDIDATE","NO_TRADE":"NO_TRADE","DEFER":"DEFER","BLOCKED":"DEFER"}
    if classification not in mapping: raise ValueError("unsupported shadow classification")
    cutoff=assessment.get("as_of")
    decision_id=assessment.get("decision_id")
    if not isinstance(cutoff,str) or not isinstance(decision_id,str): raise ValueError("decision cutoff/id missing")
    scenario_refs=[]
    selected=assessment.get("selected_scenario_id")
    if selected:
        scenario_refs=[{"scenario_id":selected,"status":"SELECTED_CONDITIONAL"}]
    elif classification=="NO_TRADE":
        scenario_refs=[{"scenario_id":s["scenario_id"],"status":"NOT_SELECTED"} for s in scenario_bundle.get("candidates",[]) if isinstance(s,dict) and isinstance(s.get("scenario_id"),str)]
    forecast_refs=[]
    if selected and isinstance(forecasts,dict):
        candidate=next((x for x in scenario_bundle.get("candidates",[]) if isinstance(x,dict) and x.get("scenario_id")==selected),None)
        timeframe=candidate.get("timeframe") if isinstance(candidate,dict) else None
        forecast_refs=[{"forecast_id":f["forecast_id"]} for f in forecasts.get("forecasts",[]) if isinstance(f,dict) and f.get("timeframe")==timeframe and isinstance(f.get("forecast_id"),str)]
    record={
      "decision_id":decision_id,"instrument":assessment.get("instrument") or context.get("instrument"),
      "decision_at":cutoff,"recorded_at":cutoff,"information_cutoff":cutoff,
      "decision_type":mapping[classification],"actor":{"type":"SYSTEM","id":"runtime-shadow-cycle"},
      "rationale":assessment.get("rationale") or "Runtime shadow assessment persisted.",
      "scenario_refs":scenario_refs,"forecast_refs":forecast_refs,"analysis_refs":[],"evidence_refs":[],
      "disagreements":{"evidence_conflicts":evidence.get("conflicts",[]),"blockers":assessment.get("blockers",[])},
      "risk_assessment":{"status":"NOT_ASSESSED","reason":"Independent risk pipeline not connected to runtime cycle."},
      "authorization":{"status":"NOT_REQUESTED"},
      "context_refs":{"context_hash":context.get("bundle_hash"),"evidence_hash":evidence.get("evidence_hash"),"decision_hash":assessment.get("decision_hash"),"scenario_bundle_hash":scenario_bundle.get("bundle_hash")},
      "limitations":["Persisted shadow classification is observational; no order is submitted or authorized."]
    }
    path=record_decision(root,record)
    saved=load_decision(root,decision_id)
    return {"status":"RECORDED_AND_READ_BACK","decision_id":saved["decision_id"],"decision_type":saved["decision_type"],"path":str(path),"record":saved}
