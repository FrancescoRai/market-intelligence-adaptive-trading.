"""Join immutable decisions to cutoff-eligible market outcomes without collapsing horizons."""
from datetime import datetime, timezone
import hashlib,json


def _utc(value):
    if not isinstance(value,str) or not value.strip(): raise ValueError("timezone-aware timestamp required")
    dt=datetime.fromisoformat(value.replace("Z","+00:00"))
    if dt.tzinfo is None or dt.utcoffset() is None: raise ValueError("timezone-aware timestamp required")
    return dt.astimezone(timezone.utc)


def compile_feedback_bridge(decisions,outcomes,*,as_of):
    cutoff=_utc(as_of);by={}
    for outcome in outcomes or []:
        if not isinstance(outcome,dict): continue
        did=str(outcome.get("decision_id",""))
        try:
            decision_stamp=_utc(outcome.get("decision_as_of") or outcome.get("as_of"))
            observed_stamp=_utc(outcome.get("observed_at")) if outcome.get("status")=="MATURE" else None
        except (TypeError,ValueError):
            continue
        if decision_stamp>cutoff or (observed_stamp is not None and observed_stamp>cutoff): continue
        if did: by.setdefault(did,[]).append(outcome)
    rows=[]
    for decision in decisions or []:
        if not isinstance(decision,dict): continue
        did=str(decision.get("decision_id",""))
        try: decision_at=_utc(decision.get("decision_at") or decision.get("as_of"))
        except (TypeError,ValueError): continue
        if decision_at>cutoff: continue
        matched=sorted(by.get(did,[]),key=lambda row:(row.get("horizon_bars",0),row.get("status","")))
        rows.append({"decision_id":did,"decision_type":decision.get("decision_type"),
            "market_classification":decision.get("decision_source_classification"),
            "direction":decision.get("direction"),"outcomes":matched,
            "status":"LINKED" if matched else "OUTCOME_PENDING"})
    payload={"schema_version":"decision-feedback-bridge/0.2.0","as_of":cutoff.isoformat(),
        "records":rows,"linked":sum(x["status"]=="LINKED" for x in rows),
        "pending":sum(x["status"]=="OUTCOME_PENDING" for x in rows),"read_only":True,
        "learning_enabled":False,"execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
    payload["hash"]=hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
    return payload
