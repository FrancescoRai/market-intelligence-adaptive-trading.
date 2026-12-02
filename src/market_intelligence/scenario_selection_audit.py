"""Point-in-time audit of scenario ranking, selection, abstention and exclusion."""
from __future__ import annotations
import hashlib,json
from datetime import datetime,timezone

SCHEMA="scenario-selection-audit/0.2.0"


def _utc(value):
    parsed=datetime.fromisoformat(str(value).replace("Z","+00:00"))
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("timezone-aware cutoff required")
    return parsed.astimezone(timezone.utc).isoformat()


def _hash(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()


def audit_scenario_selection(bundle,ranking,decision,lifecycle_by_scenario=None,*,as_of):
    cutoff=_utc(as_of)
    lifecycle_by_scenario=lifecycle_by_scenario if isinstance(lifecycle_by_scenario,dict) else {}
    candidates=bundle.get("candidates",[]) if isinstance(bundle,dict) else []
    ranked=ranking.get("ranked_candidates",ranking.get("candidates",[])) if isinstance(ranking,dict) else []
    ranks={}
    for index,item in enumerate(ranked or [],1):
        if not isinstance(item,dict):
            continue
        scenario_id=str(item.get("scenario_id",""))
        if scenario_id:
            ranks[scenario_id]={**item,"rank":index}

    guard=decision.get("abstention_guard",{}) if isinstance(decision.get("abstention_guard"),dict) else {}
    selected=(decision.get("selected_scenario_id") or decision.get("original_selected_scenario_id")
              or guard.get("original_selected_scenario_id") or decision.get("market_selected_scenario_id"))
    classification=(decision.get("market_classification") or guard.get("original_classification")
                    or decision.get("classification","UNKNOWN"))
    disposition=decision.get("classification","UNKNOWN")
    guard_reasons=sorted(set(str(x) for x in guard.get("reason_codes",[]) if x))
    rows=[]
    for scenario in candidates if isinstance(candidates,list) else []:
        if not isinstance(scenario,dict):
            continue
        scenario_id=str(scenario.get("scenario_id",""))
        if not scenario_id:
            continue
        rank=ranks.get(scenario_id,{})
        lifecycle=lifecycle_by_scenario.get(scenario_id,{})
        lifecycle_status=lifecycle.get("status","NOT_EVALUATED") if isinstance(lifecycle,dict) else "UNKNOWN"
        if isinstance(lifecycle,dict) and isinstance(lifecycle.get("outcome"),dict):
            lifecycle_status=lifecycle["outcome"].get("status","UNKNOWN")
        chosen=bool(selected and scenario_id==str(selected))
        reasons=[]
        if not rank:
            reasons.append("NOT_PRESENT_IN_RANKING")
        if lifecycle_status in {"INVALIDATED","EXPIRED","ERROR"}:
            reasons.append("LIFECYCLE_"+str(lifecycle_status))
        if classification in {"TRADE_CANDIDATE","NO_TRADE","WATCH","REVIEW","DEFER","BLOCKED"} and not chosen:
            reasons.append("DECISION_NOT_SELECTING_CANDIDATE")
        if chosen and guard.get("abstained"):
            reasons.extend("ABSTENTION_GUARD:"+reason for reason in guard_reasons)
        rows.append({
            "scenario_id":scenario_id,"timeframe":scenario.get("timeframe"),"direction":scenario.get("direction"),
            "rank":rank.get("rank"),"score":rank.get("ranking_score"),"rank_components":rank.get("ranking_components"),
            "decision_selected":chosen,"decision_classification":classification,"current_disposition":disposition,
            "lifecycle_status":lifecycle_status,"abstention_reasons":guard_reasons if chosen else [],
            "exclusion_reason_codes":sorted(set(reasons)),"scenario_digest":_hash(scenario),
        })
    rows.sort(key=lambda row:(row.get("rank") is None,row.get("rank") or 10**9,row["scenario_id"]))
    payload={
        "schema_version":SCHEMA,"as_of":cutoff,"candidate_count":len(rows),
        "selected_scenario_id":selected,"decision_classification":classification,
        "current_disposition":disposition,"abstained":bool(guard.get("abstained")),
        "abstention_reason_codes":guard_reasons,"records":rows,
        "execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False,
    }
    payload["audit_hash"]=_hash(payload)
    return payload
