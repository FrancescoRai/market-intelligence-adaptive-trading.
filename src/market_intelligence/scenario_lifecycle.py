"""Time-aware scenario lifecycle projection from immutable scenario evaluations.

No triggers are re-evaluated and no market direction is inferred here.
"""
from __future__ import annotations
from datetime import datetime, timezone, timedelta

def _utc(value: str) -> datetime:
    if not isinstance(value,str) or not value.strip(): raise ValueError("timestamp required")
    parsed=datetime.fromisoformat(value.replace("Z","+00:00"))
    if parsed.tzinfo is None or parsed.utcoffset() is None: raise ValueError("timestamp must be timezone-aware")
    return parsed.astimezone(timezone.utc)

def project_scenario_lifecycle(evaluations: list[dict], *, as_of: str) -> dict:
    cutoff=_utc(as_of); records=[]; counts={}
    if not isinstance(evaluations,list): raise ValueError("evaluations must be a list")
    for ev in evaluations:
        if not isinstance(ev,dict): raise ValueError("scenario evaluation must be object")
        status=ev.get("status"); start=_utc(ev.get("as_of")); horizon=ev.get("horizon_minutes")
        if not isinstance(horizon,int) or isinstance(horizon,bool) or horizon<=0: raise ValueError("horizon_minutes must be positive")
        expiry=start+timedelta(minutes=horizon)
        if cutoff<start: state="NOT_YET_OBSERVED"
        elif status=="INVALIDATED": state="INVALIDATED"
        elif status=="INSUFFICIENT_DATA": state="DATA_INSUFFICIENT"
        elif status in {"ACTIVE","WATCH","WAITING"} and cutoff>=expiry: state="HORIZON_EXPIRED_UNRESOLVED"
        else: state=status if status in {"ACTIVE","WATCH","WAITING","NOT_CONFIGURED"} else "UNRECOGNIZED_STATUS"
        counts[state]=counts.get(state,0)+1
        records.append({"scenario_id":ev.get("scenario_id"),"instrument":ev.get("instrument"),"hypothesis":ev.get("hypothesis"),
          "evaluation_status":status,"projected_lifecycle_state":state,"evaluation_as_of":ev.get("as_of"),
          "horizon_minutes":horizon,"projected_horizon_end":expiry.isoformat().replace("+00:00","Z"),"projection_cutoff":cutoff.isoformat().replace("+00:00","Z")})
    records.sort(key=lambda r:(str(r.get("instrument")),str(r.get("scenario_id"))))
    return {"schema_version":"scenario-lifecycle/0.1.0","as_of":cutoff.isoformat().replace("+00:00","Z"),"count":len(records),"state_counts":dict(sorted(counts.items())),"records":records,
      "limitations":["Projection uses evaluation as_of plus declared horizon only; no new evidence is ingested.","Expired unresolved scenarios are not classified as failed or successful.","No trade authorization, probability or execution state is produced."]}
