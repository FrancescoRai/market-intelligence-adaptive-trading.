"""Time-aware scenario lifecycle projection from frozen scenario evaluations."""
from __future__ import annotations
from datetime import datetime, timezone, timedelta

KNOWN = {"ACTIVE", "WATCH", "WAITING", "INVALIDATED", "INSUFFICIENT_DATA", "NOT_CONFIGURED"}
def _utc(value):
    if not isinstance(value,str) or not value.strip(): raise ValueError("timestamp required")
    try: parsed=datetime.fromisoformat(value.replace("Z","+00:00"))
    except ValueError as exc: raise ValueError("invalid timestamp") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None: raise ValueError("timestamp must be timezone-aware")
    return parsed.astimezone(timezone.utc)
def project_scenario_lifecycle(evaluations:list[dict],*,as_of:str)->dict:
    cutoff=_utc(as_of); records=[]; counts={}; groups={}; seen=set()
    if not isinstance(evaluations,list): raise ValueError("evaluations must be a list")
    for ev in evaluations:
        if not isinstance(ev,dict): raise ValueError("scenario evaluation must be object")
        sid=ev.get("scenario_id")
        if not isinstance(sid,str) or not sid.strip(): raise ValueError("scenario_id required")
        if sid in seen: raise ValueError("duplicate scenario_id")
        seen.add(sid)
        status=ev.get("status"); start=_utc(ev.get("as_of")); horizon=ev.get("horizon_minutes")
        if status not in KNOWN: raise ValueError("unrecognized evaluation status")
        if not isinstance(horizon,int) or isinstance(horizon,bool) or horizon<=0: raise ValueError("horizon_minutes must be positive")
        expiry=start+timedelta(minutes=horizon)
        if cutoff<start: state="NOT_YET_OBSERVED"
        elif status=="INVALIDATED": state="INVALIDATED"
        elif status=="INSUFFICIENT_DATA": state="DATA_INSUFFICIENT"
        elif status in {"ACTIVE","WATCH","WAITING"} and cutoff>=expiry: state="HORIZON_EXPIRED_UNRESOLVED"
        else: state=status
        counts[state]=counts.get(state,0)+1
        instrument=ev.get("instrument") if isinstance(ev.get("instrument"),str) else "UNKNOWN"
        timeframe=ev.get("timeframe") if isinstance(ev.get("timeframe"),str) else "UNKNOWN"
        key=(instrument,timeframe); g=groups.setdefault(key,{"scenario_count":0,"state_counts":{}})
        g["scenario_count"]+=1; g["state_counts"][state]=g["state_counts"].get(state,0)+1
        records.append({"scenario_id":sid,"instrument":instrument,"timeframe":timeframe,"hypothesis":ev.get("hypothesis"),
          "evaluation_status":status,"projected_lifecycle_state":state,"evaluation_as_of":ev.get("as_of"),
          "horizon_minutes":horizon,"projected_horizon_end":expiry.isoformat().replace("+00:00","Z"),"projection_cutoff":cutoff.isoformat().replace("+00:00","Z")})
    records.sort(key=lambda r:(r["instrument"],r["timeframe"],r["scenario_id"]))
    rollups=[{"instrument":k[0],"timeframe":k[1],"scenario_count":v["scenario_count"],"state_counts":dict(sorted(v["state_counts"].items()))} for k,v in sorted(groups.items())]
    return {"schema_version":"scenario-lifecycle/0.3.0","as_of":cutoff.isoformat().replace("+00:00","Z"),"count":len(records),"state_counts":dict(sorted(counts.items())),"group_rollups":rollups,
      "active_or_watch_count":counts.get("ACTIVE",0)+counts.get("WATCH",0),
      "expired_unresolved_count":counts.get("HORIZON_EXPIRED_UNRESOLVED",0),
      "invalidated_count":counts.get("INVALIDATED",0),
      "data_insufficient_count":counts.get("DATA_INSUFFICIENT",0),
      "not_yet_observed_count":counts.get("NOT_YET_OBSERVED",0),"records":records,
      "limitations":["Projection uses evaluation as_of plus declared horizon only; no new evidence is ingested.","Expired unresolved scenarios are not classified as failed or successful.","Counts describe lifecycle states, not trade performance or probabilities.","No trade authorization, probability or execution state is produced."]}
