"""Point-in-time forecast and methodology learning review; never changes model weights."""
from __future__ import annotations
from datetime import datetime, timezone
from typing import Any

def _dt(value: str) -> datetime:
    parsed=datetime.fromisoformat(value.replace("Z","+00:00"))
    if parsed.tzinfo is None: raise ValueError("timestamp must include timezone")
    return parsed.astimezone(timezone.utc)

def review_forecast_skill(records: list[dict], *, as_of: str, group_by: tuple[str,...]=("methodology","timeframe")) -> dict:
    """Summarize only evaluations recorded by cutoff; no future observations or inferred scores."""
    cutoff=_dt(as_of); rows=[]; excluded=0
    for rec in records:
        if not isinstance(rec,dict): excluded+=1; continue
        evaluated=rec.get("evaluated_at")
        if not evaluated:
            excluded+=1; continue
        try:
            if _dt(evaluated)>cutoff: excluded+=1; continue
        except Exception:
            excluded+=1; continue
        outcome=rec.get("outcome")
        if outcome not in ("SUCCESS","FAILURE","PARTIAL","INCONCLUSIVE"): excluded+=1; continue
        rows.append(rec)
    buckets={}
    for rec in rows:
        key=tuple(str(rec.get(k,"UNKNOWN")) for k in group_by)
        b=buckets.setdefault(key,{"evaluated":0,"success":0,"failure":0,"partial":0,"inconclusive":0,"methodology_examples":[]})
        b["evaluated"]+=1; b[outcome_key(rec["outcome"])]+=1
        b["methodology_examples"].append(rec.get("forecast_id") or rec.get("review_id") or "UNIDENTIFIED")
    summaries=[]
    for key,b in sorted(buckets.items()):
        decisive=b["success"]+b["failure"]
        b["success_rate_on_decisive"]=b["success"]/decisive if decisive else None
        b["decisive_sample_size"]=decisive
        b["methodology_examples"]=b["methodology_examples"][:20]
        summaries.append({"group":dict(zip(group_by,key)),**b})
    return {"schema_version":"forecast-skill-review/0.1.0","as_of":as_of,"groups":summaries,
      "eligible_records":len(rows),"excluded_records":excluded,"interpretation":"Descriptive retrospective summary only; not causal attribution, parameter optimization or live authorization."}

def outcome_key(outcome:str)->str:
    return {"SUCCESS":"success","FAILURE":"failure","PARTIAL":"partial","INCONCLUSIVE":"inconclusive"}[outcome]
