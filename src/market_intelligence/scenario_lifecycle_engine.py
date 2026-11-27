"""Closed-bar conditional scenario lifecycle tracking, descriptive and fail-closed."""
from __future__ import annotations
import hashlib,json
from datetime import datetime

def _hash(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()

def evaluate_scenario_lifecycle(scenario,closed_bars,*,as_of):
    if not isinstance(scenario,dict) or scenario.get("status")!="CONDITIONAL_ONLY":raise ValueError("only conditional candidates supported")
    cutoff=datetime.fromisoformat(as_of.replace("Z","+00:00"))
    if cutoff.tzinfo is None:raise ValueError("timezone-aware cutoff required")
    eligible=[]
    for bar in closed_bars:
        t=datetime.fromisoformat(bar["time"].replace("Z","+00:00"))
        if t.tzinfo is None:raise ValueError("bar timestamps require timezone")
        if t<=cutoff:eligible.append((t,bar))
    eligible.sort(key=lambda x:x[0])
    trigger=scenario.get("trigger",{}); condition=trigger.get("condition");level=trigger.get("level")
    status="AWAITING_TRIGGER";trigger_time=None;trigger_price=None
    if condition in {"close_above","close_below"} and isinstance(level,(int,float)):
        for t,b in eligible:
            try:close=float(b["close"])
            except (KeyError,TypeError,ValueError):continue
            if condition=="close_above" and close>level or condition=="close_below" and close<level:
                status="CONDITION_MET";trigger_time=t.isoformat();trigger_price=close;break
    elif condition=="await_new_confirmed_evidence":
        status="AWAITING_CONFIRMATION"
    else:
        status="UNSUPPORTED_TRIGGER"; 
    result={"schema_version":"scenario-lifecycle/0.1.0","scenario_id":scenario.get("scenario_id"),"instrument":scenario.get("instrument"),"as_of":cutoff.isoformat(),"status":status,"trigger_condition":condition,"trigger_level":level,"trigger_observed_at":trigger_time,"trigger_observed_close":trigger_price,"eligible_closed_bar_count":len(eligible),"lifecycle_events":[{"event":"TRIGGER_OBSERVED","occurred_at":trigger_time,"close":trigger_price}] if trigger_time else [],"limitations":["Lifecycle evaluates only supported closed-bar trigger semantics; no intrabar path or execution is simulated.","Scenario invalidation, expiry and full lifecycle transitions are not yet implemented.","Condition confirmation does not authorize execution."]}
    result["lifecycle_hash"]=_hash(result);return result
