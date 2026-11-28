"""Aggregate immutable shadow decision veto reasons by causal cutoff."""
from datetime import datetime,timezone
import hashlib,json
from collections import Counter
SCHEMA="shadow-veto-rollup/0.2.0"


def _utc(value):
    if not isinstance(value,str) or not value.strip():raise ValueError("timezone-aware timestamp required")
    dt=datetime.fromisoformat(value.replace("Z","+00:00"))
    if dt.tzinfo is None or dt.utcoffset() is None:raise ValueError("timezone-aware timestamp required")
    return dt.astimezone(timezone.utc)


def rollup_veto_reasons(records,*,as_of):
    cutoff=_utc(as_of);causal=[];skipped=[];counts=Counter()
    for row in records or []:
        if not isinstance(row,dict):continue
        try: stamp=_utc(row.get("decision_at") or row.get("as_of"))
        except (TypeError,ValueError):
            skipped.append({"decision_id":row.get("decision_id"),"reason":"INVALID_TIMESTAMP"});continue
        if stamp>cutoff:
            skipped.append({"decision_id":row.get("decision_id"),"reason":"AFTER_CUTOFF"});continue
        causal.append(row)
        if row.get("decision_type") in {"BLOCKED","DEFER","NO_TRADE","WATCH","REVIEW"}:
            reasons=[]
            reasons.extend(row.get("reason_codes",[]) if isinstance(row.get("reason_codes"),list) else [])
            reasons.extend(row.get("blockers",[]) if isinstance(row.get("blockers"),list) else [])
            admission=row.get("admission_assessment")
            if isinstance(admission,dict):reasons.extend(admission.get("reason_codes",[]));reasons.extend(admission.get("blockers",[]))
            risk=row.get("risk_assessment")
            if isinstance(risk,dict):reasons.extend(risk.get("reason_codes",[]))
            disagreements=row.get("disagreements")
            if isinstance(disagreements,dict):reasons.extend(disagreements.get("blockers",[]))
            counts.update(str(item) for item in reasons if item is not None)
    payload={"schema_version":SCHEMA,"as_of":cutoff.isoformat(),"reviewed_record_count":len(causal),
        "reason_counts":dict(sorted(counts.items())),"skipped":skipped,"interpretation":"FREQUENCY_ONLY",
        "execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
    payload["rollup_hash"]=hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
    return payload
