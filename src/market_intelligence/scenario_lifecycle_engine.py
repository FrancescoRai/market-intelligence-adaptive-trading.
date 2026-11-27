"""Cutoff-aware scenario lifecycle with deterministic trigger, invalidation and expiry."""
from __future__ import annotations
import hashlib,json
from datetime import datetime,timezone

def _utc(v):
    if not isinstance(v,str): raise ValueError("timestamp text required")
    d=datetime.fromisoformat(v.replace("Z","+00:00"))
    if d.tzinfo is None or d.utcoffset() is None: raise ValueError("timezone required")
    return d.astimezone(timezone.utc)

def _hash(v):
    return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()

def _condition(rule,bar):
    if not isinstance(rule,dict): return False
    cond=rule.get("condition");level=rule.get("level")
    if cond not in {"close_above","close_below","close_at_or_above","close_at_or_below"} or not isinstance(level,(int,float)): return False
    try: close=float(bar["close"])
    except (TypeError,ValueError,KeyError): return False
    if not __import__("math").isfinite(close): return False
    return {"close_above":close>level,"close_below":close<level,"close_at_or_above":close>=level,"close_at_or_below":close<=level}[cond]

def evaluate_scenario_lifecycle(scenario,closed_bars,*,as_of):
    if not isinstance(scenario,dict) or scenario.get("status")!="CONDITIONAL_ONLY": raise ValueError("only conditional scenarios supported")
    cutoff=_utc(as_of); eligible=[]; invalid_timestamp_count=0; raw_eligible_count=0
    for bar in closed_bars:
        if not isinstance(bar,dict): continue
        try: t=_utc(bar.get("time"))
        except (TypeError,ValueError): invalid_timestamp_count+=1; continue
        if t<=cutoff:
            raw_eligible_count+=1; eligible.append((t,bar))
    eligible.sort(key=lambda x:x[0])
    # Deduplicate bars deterministically: latest occurrence supplied for a timestamp.
    unique={}
    for t,b in eligible: unique[t]=b
    eligible=sorted(unique.items(),key=lambda x:x[0])
    trigger=scenario.get("trigger") or {}; invalidation=scenario.get("invalidation")
    expiry=scenario.get("expiry") or {}; trigger_condition=trigger.get("condition")
    trigger_index=None;trigger_event=None;invalid_event=None;expired=False;state="AWAITING_TRIGGER"
    for i,(t,b) in enumerate(eligible):
        if trigger_index is None:
            if trigger_condition=="await_new_confirmed_evidence":
                state="AWAITING_CONFIRMATION"; continue
            if _condition(trigger,b):
                trigger_index=i;trigger_event={"event":"TRIGGER_OBSERVED","occurred_at":t.isoformat(),"close":float(b["close"])};state="ACTIVE_CONDITION"
                # Trigger bar does not count toward expiry or post-trigger invalidation.
                continue
        if trigger_index is not None:
            bars_since_trigger=i-trigger_index
            if _condition(invalidation,b):
                invalid_event={"event":"INVALIDATION_OBSERVED","occurred_at":t.isoformat(),"close":float(b["close"])};state="INVALIDATED";break
            max_bars=expiry.get("bars")
            if isinstance(max_bars,int) and not isinstance(max_bars,bool) and max_bars>0 and bars_since_trigger>=max_bars:
                state="EXPIRED";expired=True;break
    if state=="ACTIVE_CONDITION": state="CONDITION_MET"
    events=[e for e in (trigger_event,invalid_event) if e]
    payload={"schema_version":"scenario-lifecycle/0.3.0","scenario_id":scenario.get("scenario_id"),"instrument":scenario.get("instrument"),"as_of":cutoff.isoformat(),"status":state,"trigger_condition":trigger_condition,"trigger_level":trigger.get("level"),"invalidation_rule":invalidation,"expiry_rule":expiry,"trigger_observed_at":trigger_event.get("occurred_at") if trigger_event else None,"trigger_observed_close":trigger_event.get("close") if trigger_event else None,"invalidation_observed_at":invalid_event.get("occurred_at") if invalid_event else None,"eligible_closed_bar_count":raw_eligible_count,"deduplicated_bar_count":len(eligible),"invalid_timestamp_bar_count":invalid_timestamp_count,"duplicate_bar_count":raw_eligible_count-len(eligible),"lifecycle_events":events,"limitations":["Only supplied closed bars at or before cutoff are evaluated.","Trigger bar is excluded from post-trigger expiry and invalidation checks.","Invalidation and expiry are evaluated only where explicit supported rules are supplied.","Lifecycle state does not authorize execution or simulate intrabar fills."]}
    payload["lifecycle_hash"]=_hash(payload);return payload

def evaluate_scenario_bundle_lifecycle(bundle,closed_bars_by_timeframe,*,as_of):
    """Evaluate conditional candidates against per-timeframe closed-bar streams."""
    if not isinstance(bundle,dict) or bundle.get("schema_version")!="conditional-scenarios/0.1.0": raise ValueError("scenario bundle schema mismatch")
    if not isinstance(closed_bars_by_timeframe,dict): raise ValueError("bars map must be an object")
    cutoff=_utc(as_of);results=[]
    for candidate in bundle.get("candidates",[]):
        if not isinstance(candidate,dict) or candidate.get("status")!="CONDITIONAL_ONLY": continue
        tf=candidate.get("timeframe")
        try:
            outcome=evaluate_scenario_lifecycle(candidate,closed_bars_by_timeframe.get(tf,[]),as_of=cutoff.isoformat())
            results.append({"scenario_id":candidate.get("scenario_id"),"timeframe":tf,"outcome":outcome})
        except Exception as exc:
            results.append({"scenario_id":candidate.get("scenario_id"),"timeframe":tf,"status":"ERROR","error_type":type(exc).__name__})
    payload={"schema_version":"scenario-lifecycle-bundle/0.1.0","as_of":cutoff.isoformat(),"scenario_bundle_hash":bundle.get("bundle_hash"),"candidate_count":len(bundle.get("candidates",[])),"evaluated_count":sum("outcome" in x for x in results),"error_count":sum(x.get("status")=="ERROR" for x in results),"results":results,"execution_authorized":False,"order_submission_allowed":False}
    payload["bundle_hash"]=_hash(payload);return payload
