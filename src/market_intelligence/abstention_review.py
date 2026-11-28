"""Causal retrospective review of abstentions against supplied outcome observations."""
from datetime import datetime, timezone
import hashlib,json
SCHEMA="abstention-review/0.2.0"


def _utc(value):
    if not isinstance(value,str) or not value.strip():raise ValueError("timezone-aware timestamp required")
    dt=datetime.fromisoformat(value.replace("Z","+00:00"))
    if dt.tzinfo is None or dt.utcoffset() is None:raise ValueError("timezone-aware timestamp required")
    return dt.astimezone(timezone.utc)


def review_abstentions(records,*,as_of):
    cutoff=_utc(as_of);out=[];skipped=[]
    for row in records or []:
        if not isinstance(row,dict):continue
        cls=row.get("classification") or row.get("decision_type")
        if cls not in {"NO_TRADE","WATCH","REVIEW","DEFER","BLOCKED"}:continue
        try:
            stamp=_utc(row.get("decision_as_of") or row.get("as_of") or row.get("decision_at"))
            observed=_utc(row.get("observed_at")) if row.get("status")=="MATURE" else None
        except (TypeError,ValueError):
            skipped.append({"decision_id":row.get("decision_id"),"reason":"INVALID_TIMESTAMP"});continue
        if stamp>cutoff or (observed is not None and observed>cutoff):
            skipped.append({"decision_id":row.get("decision_id"),"reason":"AFTER_CUTOFF"});continue
        outcome=row.get("outcome_directional_change_pct")
        if outcome is None and row.get("status")=="MATURE":
            outcome=row.get("directional_change_pct")
        out.append({"decision_id":row.get("decision_id"),"as_of":stamp.isoformat(),
            "classification":cls,"reason_codes":row.get("reason_codes",row.get("blockers",[])),
            "outcome_observation_available":outcome is not None,
            "outcome_directional_change_pct":outcome,"outcome_status":row.get("status","NOT_LINKED"),
            "horizon_bars":row.get("horizon_bars"),"observed_at":observed.isoformat() if observed else None,
            "review_label":row.get("review_label","UNREVIEWED")})
    payload={"schema_version":SCHEMA,"as_of":cutoff.isoformat(),"abstention_count":len(out),
        "records":out,"skipped":skipped,
        "limitations":["Abstention outcome does not establish missed profit or loss.",
        "No execution, opportunity-cost or counterfactual modeling.",
        "Market-direction changes are not trade returns."],
        "execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
    payload["review_hash"]=hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
    return payload
