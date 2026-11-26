"""Fail-closed deterministic decision/risk consistency gate; review only."""
from __future__ import annotations
from datetime import datetime, timezone

def _dt(v):
    if not isinstance(v,str): raise ValueError("timestamp must be ISO string")
    d=datetime.fromisoformat(v.replace("Z","+00:00"))
    if d.tzinfo is None or d.utcoffset() is None: raise ValueError("timezone required")
    return d.astimezone(timezone.utc)

def evaluate_decision_risk_control(*,as_of,decision,scenario,forecast,risk,integrity=None):
    cutoff=_dt(as_of); blockers=[]; warnings=[]
    for name,item in (("decision",decision),("scenario",scenario),("forecast",forecast),("risk",risk)):
        if not isinstance(item,dict): blockers.append(name.upper()+"_MISSING")
    if blockers: return _result("BLOCKED",blockers,warnings,as_of)
    for name,item in (("decision",decision),("scenario",scenario),("forecast",forecast),("risk",risk)):
        if item.get("status") in {"BLOCKED","FAIL","FAILED","INVALID","INVALIDATED"}: blockers.append(name.upper()+"_STATUS_BLOCK")
    if decision.get("decision_id") is None: blockers.append("DECISION_ID_MISSING")
    if scenario.get("scenario_id") is None: blockers.append("SCENARIO_ID_MISSING")
    if forecast.get("forecast_id") is None: blockers.append("FORECAST_ID_MISSING")
    for key in ("instrument",):
        vals=[x.get(key) for x in (decision,scenario,forecast)]
        if any(not isinstance(v,str) or not v.strip() for v in vals) or len(set(v.upper() for v in vals if isinstance(v,str)))!=1: blockers.append("INSTRUMENT_MISMATCH")
    if decision.get("scenario_id") and decision.get("scenario_id")!=scenario.get("scenario_id"): blockers.append("DECISION_SCENARIO_LINK_MISMATCH")
    if forecast.get("scenario_id") and forecast.get("scenario_id")!=scenario.get("scenario_id"): blockers.append("FORECAST_SCENARIO_LINK_MISMATCH")
    for name,item in (("decision",decision),("scenario",scenario),("forecast",forecast),("risk",risk)):
        stamp=item.get("as_of") or item.get("decision_at") or item.get("issued_at") or item.get("evaluated_at")
        try:
            if stamp and _dt(stamp)>cutoff: blockers.append(name.upper()+"_AFTER_CUTOFF")
        except Exception: blockers.append(name.upper()+"_TIMESTAMP_INVALID")
    if forecast.get("information_cutoff"):
        try:
            if _dt(forecast["information_cutoff"])>cutoff: blockers.append("FORECAST_INFORMATION_CUTOFF_AFTER_AS_OF")
        except Exception: blockers.append("FORECAST_CUTOFF_INVALID")
    if risk.get("status") not in {"PASS","CLEAR","ASSESSED","WITHIN_LIMITS","OK"}: blockers.append("RISK_NOT_CLEAR")
    if risk.get("execution_authorized") is True: warnings.append("EXTERNAL_EXECUTION_AUTHORIZATION_FLAG_IGNORED")
    if integrity is not None and (not isinstance(integrity,dict) or integrity.get("valid") is not True): blockers.append("INTEGRITY_NOT_VALID")
    status="BLOCKED" if blockers else "REVIEW_REQUIRED"
    return _result(status,blockers,warnings,as_of,{"decision_id":decision.get("decision_id"),"scenario_id":scenario.get("scenario_id"),"forecast_id":forecast.get("forecast_id"),"risk_status":risk.get("status")})

def _result(status,blockers,warnings,as_of,links=None):
    return {"schema_version":"decision-risk-control/0.1.0","status":status,"as_of":as_of,"blockers":sorted(set(blockers)),"warnings":warnings,"links":links or {},"execution_authorized":False,"order_submission_allowed":False,"limitations":["Deterministic consistency screen only; not a trading signal, account-risk certification, or execution authorization."]}
