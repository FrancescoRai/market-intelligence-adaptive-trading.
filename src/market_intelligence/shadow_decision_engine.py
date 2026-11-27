"""Fail-closed shadow Decision Engine over integrated evidence/scenario packets."""
from __future__ import annotations
import hashlib,json
from datetime import datetime, timezone

def _hash(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()

def _utc(value):
    d=datetime.fromisoformat(str(value).replace("Z","+00:00"))
    if d.tzinfo is None or d.utcoffset() is None: raise ValueError("timezone required")
    return d.astimezone(timezone.utc)

def assess_market_decision(*,context,evidence,scenarios,prioritization,quality_veto,as_of=None,lifecycle_by_scenario=None):
    cutoff=as_of or context.get("as_of")
    cutoff_dt=_utc(cutoff)
    for name,obj in (("context",context),("evidence",evidence),("scenarios",scenarios),("prioritization",prioritization)):
        if not isinstance(obj,dict):raise ValueError(name+" bundle must be object")
        if obj.get("as_of") and _utc(obj["as_of"])>cutoff_dt:raise ValueError(name+" beyond decision cutoff")
    blockers=[]
    lifecycle_by_scenario=lifecycle_by_scenario or {}
    if quality_veto.get("status")=="BLOCKED":blockers.extend(quality_veto.get("reason_codes",quality_veto.get("blockers",["QUALITY_VETO_BLOCKED"])))
    if evidence.get("blockers"): blockers.extend(evidence["blockers"])
    if evidence.get("directional_bias")=="UNKNOWN":blockers.append("DIRECTIONAL_EVIDENCE_UNKNOWN")
    ranked=prioritization.get("ranked_scenarios",[])
    viable=[s for s in ranked if s.get("status")=="CONDITIONAL_ONLY" and s.get("direction") in {"BULLISH","BEARISH"} and lifecycle_by_scenario.get(str(s.get("scenario_id")),{}).get("status") not in {"INVALIDATED","EXPIRED","ERROR"}]
    top=viable[0] if viable else None
    bias=evidence.get("directional_bias")
    if blockers:
        classification="BLOCKED"
        rationale="Data integrity, causal cutoff or evidence blockers prevent assessment."
    elif not top or bias not in {"BULLISH","BEARISH"}:
        classification="NO_TRADE"
        rationale="No directional conditional scenario sufficiently supported for further review."
        blockers.append("NO_DIRECTIONAL_SCENARIO_CANDIDATE")
    elif top["direction"]!=bias or top.get("rank_score",0)<15:
        classification="DEFER"
        rationale="Scenario/evidence alignment or review-priority threshold is insufficient."
        blockers.append("SCENARIO_ALIGNMENT_OR_PRIORITY_INSUFFICIENT")
    else:
        classification="TRADE_CANDIDATE"
        rationale="Evidence-aligned conditional scenario selected for independent risk review only."
    result={"schema_version":"shadow-decision-assessment/0.1.0","instrument":context.get("instrument"),"as_of":cutoff,"decision_id":"DEC-"+_hash({"cutoff":cutoff,"context":context.get("bundle_hash"),"evidence":evidence.get("evidence_hash"),"priority":prioritization.get("prioritization_hash")})[:24],"classification":classification,"direction":top.get("direction") if top and classification=="TRADE_CANDIDATE" else None,"selected_scenario_id":top.get("scenario_id") if top and classification=="TRADE_CANDIDATE" else None,"selected_scenario_priority":top.get("rank_score") if top and classification=="TRADE_CANDIDATE" else None,"selected_scenario_lifecycle_status":lifecycle_by_scenario.get(str(top.get("scenario_id")),{}).get("status") if top else None,"directional_bias":bias,"evidence_score":evidence.get("directional_evidence_score"),"rationale":rationale,"blockers":sorted(set(blockers)),"risk_review_required":classification=="TRADE_CANDIDATE","risk_review_status":"NOT_ASSESSED","risk_sizing":None,"probability":None,"execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False,"limitations":["This classification is not a trade instruction or authorization.","Risk assessment, broker/account constraints, cost modeling and independent validation remain external.","Thresholds are initial transparent heuristics and require backtesting and governance."]}
    result["decision_hash"]=_hash(result);return result
