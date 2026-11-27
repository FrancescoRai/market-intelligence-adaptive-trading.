"""Immutable-style snapshot of candidate selection and exclusion (descriptive)."""
from __future__ import annotations
import hashlib, json
from datetime import datetime, timezone

SCHEMA="scenario-selection-audit/0.1.0"

def _utc(v):
    d=datetime.fromisoformat(str(v).replace("Z","+00:00"))
    if d.tzinfo is None or d.utcoffset() is None: raise ValueError("timezone-aware cutoff required")
    return d.astimezone(timezone.utc).isoformat()

def _hash(v):
    return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()

def audit_scenario_selection(bundle, ranking, decision, lifecycle_by_scenario=None, *, as_of):
    cutoff=_utc(as_of); lifecycle_by_scenario=lifecycle_by_scenario or {}
    candidates=bundle.get("candidates",[]) if isinstance(bundle,dict) else []
    ranked=ranking.get("ranked_candidates",ranking.get("candidates",[])) if isinstance(ranking,dict) else []
    ranks={}
    for i,item in enumerate(ranked or [],1):
        sid=str(item.get("scenario_id",""))
        if sid:ranks[sid]={**item,"rank":i}
    selected=decision.get("selected_scenario_id") or decision.get("scenario_id")
    classification=decision.get("classification","UNKNOWN")
    rows=[]
    for s in candidates:
        sid=str(s.get("scenario_id",""))
        rank=ranks.get(sid,{})
        lc=lifecycle_by_scenario.get(sid,{})
        status=str(lc.get("status","NOT_EVALUATED"))
        chosen=bool(selected and sid==str(selected))
        reasons=[]
        if not rank: reasons.append("NOT_PRESENT_IN_RANKING")
        if status in {"INVALIDATED","EXPIRED","ERROR"}: reasons.append("LIFECYCLE_"+status)
        if classification in {"NO_TRADE","WATCH","REVIEW","DEFER","BLOCKED"} and not chosen: reasons.append("DECISION_NOT_SELECTING_CANDIDATE")
        rows.append({"scenario_id":sid,"timeframe":s.get("timeframe"),"direction":s.get("direction"),"rank":rank.get("rank"),"score":rank.get("ranking_score"),"rank_components":rank.get("ranking_components"),"decision_selected":chosen,"decision_classification":classification,"lifecycle_status":status,"exclusion_reason_codes":sorted(set(reasons)),"scenario_digest":_hash(s)})
    rows.sort(key=lambda x:(x.get("rank") is None,x.get("rank") or 10**9,x["scenario_id"]))
    payload={"schema_version":SCHEMA,"as_of":cutoff,"candidate_count":len(rows),"selected_scenario_id":selected,"decision_classification":classification,"records":rows,"execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
    payload["audit_hash"]=_hash(payload)
    return payload
