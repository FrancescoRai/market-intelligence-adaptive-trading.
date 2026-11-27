"""Descriptive event-window statistics; deliberately does not infer causality."""
from __future__ import annotations
from datetime import datetime
SCHEMA="macro-event-reaction-study/0.1.0"
def _dt(x):
    d=datetime.fromisoformat(str(x).replace("Z","+00:00"))
    if d.tzinfo is None: raise ValueError("timestamps must be timezone-aware")
    return d
def study_event_windows(*,event,observations,windows,baseline=None,as_of):
    cutoff=_dt(as_of); scheduled=_dt(event["scheduled_at"]); event_available=_dt(event["available_at"])
    if event_available>cutoff: return {"schema_version":SCHEMA,"status":"EVENT_NOT_YET_AVAILABLE","results":[]}
    usable=[]
    for o in observations:
        t=_dt(o["available_at"]); obs_time=_dt(o.get("observed_at",o["available_at"]))
        if t<=cutoff and obs_time<=cutoff: usable.append(o)
    results=[]
    for window in windows:
        start=int(window["start_minutes"]); end=int(window["end_minutes"])
        if start>=end: raise ValueError("window start must be before end")
        selected=[]
        for o in usable:
            obs_time=_dt(o.get("observed_at",o["available_at"]))
            minutes=(obs_time-scheduled).total_seconds()/60
            if start<=minutes<=end: selected.append(o)
        selected.sort(key=lambda x:_dt(x.get("observed_at",x["available_at"])))
        vals=[]
        for o in selected:
            v=o.get("values",{})
            if isinstance(v.get("return"),(int,float)): vals.append(float(v["return"]))
        results.append({"window":window,"observation_count":len(selected),"return_observation_count":len(vals),"sum_return":sum(vals) if vals else None,"min_return":min(vals) if vals else None,"max_return":max(vals) if vals else None,"observations":[x.get("observation_id") for x in selected]})
    baseline_summary=None
    if baseline:
        selected=[o for o in usable if baseline.get("start")<=o.get("observed_at","")<=baseline.get("end")]
        vals=[float(o["values"]["return"]) for o in selected if isinstance(o.get("values",{}).get("return"),(int,float))]
        baseline_summary={"observation_count":len(selected),"return_count":len(vals),"sum_return":sum(vals) if vals else None}
    return {"schema_version":SCHEMA,"status":"DESCRIPTIVE_ONLY","event_id":event.get("event_id"),"instrument":event.get("instrument"),"as_of":cutoff.isoformat(),"scheduled_at":scheduled.isoformat(),"windows":results,"baseline":baseline_summary,"limitations":["Descriptive association only; not causal attribution.","Observation timestamps must reflect source time; available_at enforces information visibility.","No trading signal or execution recommendation is produced."]}
