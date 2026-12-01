"""Deterministic opportunity monitoring from explicit, cutoff-scoped observations.

This module evaluates lifecycle freshness and invalidation without inventing market
prices or signals. It is advisory only and fails closed on malformed inputs.
"""
from __future__ import annotations
from datetime import datetime, timezone
import hashlib, json

SCHEMA="opportunity-monitor/0.1.0"
TERMINAL={"INVALIDATED","REJECTED","EXPIRED","RESOLVED"}

def _dt(value):
    if not isinstance(value,str): raise ValueError("timezone-aware timestamp required")
    dt=datetime.fromisoformat(value.replace("Z","+00:00"))
    if dt.tzinfo is None or dt.utcoffset() is None: raise ValueError("timezone required")
    return dt.astimezone(timezone.utc)

def _hash(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()

def monitor_opportunity(*, opportunity, observation, as_of, max_age_seconds, current_price=None):
    """Produce deterministic monitoring status using supplied evidence only."""
    if not isinstance(opportunity,dict) or not isinstance(observation,dict): raise ValueError("object inputs required")
    if not isinstance(max_age_seconds,int) or max_age_seconds<0: raise ValueError("max_age_seconds must be nonnegative integer")
    cutoff=_dt(as_of); observed_at=_dt(observation.get("as_of"))
    if observed_at>cutoff: raise ValueError("observation is after cutoff")
    oid=opportunity.get("opportunity_id")
    if not isinstance(oid,str) or not oid.strip(): raise ValueError("opportunity_id required")
    state=opportunity.get("state","DEVELOPING")
    if state not in {"DETECTED","INCOMPLETE","DEVELOPING","REVIEWABLE","ACTIVE_REVIEW","BLOCKED","INVALIDATED","REJECTED","EXPIRED","RESOLVED"}: raise ValueError("unknown lifecycle state")
    age=(cutoff-observed_at).total_seconds()
    reasons=[]
    status="MONITORING"
    if state in TERMINAL:
        status="TERMINAL"; reasons.append("LIFECYCLE_TERMINAL")
    elif age>max_age_seconds:
        status="STALE"; reasons.append("OBSERVATION_STALE")
    elif observation.get("data_quality") not in {"VALID","PASS","GOOD"}:
        status="DATA_QUALITY_BLOCKED"; reasons.append("OBSERVATION_DATA_QUALITY_NOT_PASS")
    else:
        invalidation=opportunity.get("invalidation_price")
        side=opportunity.get("direction")
        if invalidation is not None:
            if isinstance(current_price,(int,float)) and isinstance(invalidation,(int,float)):
                if side=="BULLISH" and current_price<=invalidation: status="INVALIDATED"; reasons.append("PRICE_INVALIDATION_REACHED")
                elif side=="BEARISH" and current_price>=invalidation: status="INVALIDATED"; reasons.append("PRICE_INVALIDATION_REACHED")
                elif side not in {"BULLISH","BEARISH"}: reasons.append("DIRECTION_UNDEFINED")
            else: reasons.append("INVALIDATION_PRICE_NOT_EVALUATED")
    result={"schema_version":SCHEMA,"opportunity_id":oid,"as_of":cutoff.isoformat(),"observation_as_of":observed_at.isoformat(),
      "age_seconds":age,"max_age_seconds":max_age_seconds,"prior_state":state,"monitor_status":status,
      "reason_codes":reasons,"price_invalidation_evaluated":isinstance(current_price,(int,float)) and isinstance(opportunity.get("invalidation_price"),(int,float)),
      "execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
    result["monitor_hash"]=_hash(result)
    return result

def monitor_opportunity_batch(*, rows, as_of, max_age_seconds):
    """Monitor a batch; isolate row errors and reject duplicate opportunity IDs."""
    if not isinstance(rows,list): raise ValueError("rows must be list")
    results=[]; errors=[]; seen=set()
    for index,row in enumerate(rows):
        if not isinstance(row,dict):
            errors.append({"index":index,"error_code":"ROW_NOT_OBJECT"}); continue
        opportunity=row.get("opportunity"); observation=row.get("observation")
        oid=opportunity.get("opportunity_id") if isinstance(opportunity,dict) else None
        if not isinstance(oid,str) or not oid.strip():
            errors.append({"index":index,"error_code":"IDENTITY_INVALID"}); continue
        if oid in seen:
            errors.append({"index":index,"opportunity_id":oid,"error_code":"DUPLICATE_ID"}); continue
        seen.add(oid)
        try:
            results.append(monitor_opportunity(opportunity=opportunity,observation=observation,as_of=as_of,
                max_age_seconds=max_age_seconds,current_price=row.get("current_price")))
        except (ValueError,TypeError) as exc:
            errors.append({"index":index,"opportunity_id":oid,"error_type":type(exc).__name__})
    summary={"schema_version":"opportunity-monitor-batch/0.1.0","as_of":_dt(as_of).isoformat(),
      "input_count":len(rows),"monitored_count":len(results),"error_count":len(errors),
      "results":results,"errors":errors,"execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
    summary["batch_hash"]=_hash(summary)
    return summary
