"""A412: cutoff-safe decision/forecast/outcome feedback consolidation.

This module is descriptive and research-only. It deliberately does not train,
change gates, tune parameters, infer P&L, or authorize execution.
"""
from __future__ import annotations
from datetime import datetime, timezone
import hashlib, json
from collections import defaultdict

SCHEMA = "decision-feedback-cycle/0.1.0"
DISABLED = {"execution_authorized": False, "order_submission_allowed": False,
            "live_trading_enabled": False, "learning_enabled": False}

def _utc(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("timezone-aware ISO timestamp required")
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if dt.tzinfo is None or dt.utcoffset() is None:
        raise ValueError("timezone-aware timestamp required")
    return dt.astimezone(timezone.utc)

def _safe_num(v):
    if isinstance(v, bool) or not isinstance(v, (int,float)): return None
    if not (-float("inf") < float(v) < float("inf")): return None
    return float(v)

def compile_decision_feedback_cycle(*, decisions, forecasts, outcomes, as_of):
    """Consolidate explicit immutable IDs and cutoff-valid records.

    An outcome is accepted for a forecast only when it explicitly references its
    forecast_id and has a valid observed/evaluated timestamp at/before cutoff.
    Decision links must be explicit forecast_refs; no implicit nearest matching.
    """
    cutoff = _utc(as_of)
    if not all(isinstance(x,list) for x in (decisions,forecasts,outcomes)):
        raise ValueError("decisions, forecasts and outcomes must be lists")
    issues=[]
    def index(rows, idkey, label):
        result={}
        for row in rows:
            if not isinstance(row,dict) or not isinstance(row.get(idkey),str) or not row[idkey]:
                issues.append(label+"_INVALID_RECORD"); continue
            if row[idkey] in result: issues.append(label+"_DUPLICATE_ID"); continue
            result[row[idkey]]=row
        return result
    dmap=index(decisions,"decision_id","DECISION")
    fmap=index(forecasts,"forecast_id","FORECAST")
    omap=index(outcomes,"outcome_id","OUTCOME")
    visible_d={}
    for did,d in dmap.items():
        try: decision_stamp=_utc(d.get("decision_at") or d.get("as_of"))
        except (ValueError,TypeError): issues.append("DECISION_TIMESTAMP_INVALID"); continue
        if decision_stamp<=cutoff: visible_d[did]=d
    visible_f={}
    for fid,f in fmap.items():
        try: issued=_utc(f.get("issued_at") or f.get("forecast_at") or f.get("created_at"))
        except (ValueError,TypeError): issues.append("FORECAST_TIMESTAMP_INVALID");continue
        if issued<=cutoff: visible_f[fid]=f
    visible_o={}
    for oid,o in omap.items():
        try:
            observed=_utc(o.get("observed_at") or o.get("outcome_at"))
            evaluated_raw=o.get("evaluated_at")
            evaluated=_utc(evaluated_raw) if evaluated_raw else observed
        except (ValueError,TypeError): issues.append("OUTCOME_TIMESTAMP_INVALID");continue
        # The outcome is visible only once its evaluation was completed, not
        # merely when the underlying market observation occurred.
        if observed<=cutoff and evaluated<=cutoff: visible_o[oid]=o
        elif observed<=cutoff and evaluated>cutoff: issues.append("OUTCOME_EVALUATION_AFTER_CUTOFF")

    outcome_by_forecast=defaultdict(list)
    for o in visible_o.values():
        fid=o.get("forecast_id")
        if isinstance(fid,str) and fid in visible_f:
            f=visible_f[fid]
            try:
                issued=_utc(f.get("issued_at") or f.get("forecast_at") or f.get("created_at"))
                observed=_utc(o.get("observed_at") or o.get("outcome_at"))
            except (TypeError,ValueError): continue
            if observed<issued:
                issues.append("OUTCOME_PRECEDES_FORECAST"); continue
            outcome_by_forecast[fid].append(o)

    rows=[]; linked_forecasts=set(); linked_outcomes=set()
    for did,d in visible_d.items():
        refs=d.get("forecast_refs",[])
        if not isinstance(refs,list): issues.append("DECISION_FORECAST_REFS_INVALID");refs=[]
        entries=[]
        for ref in refs:
            fid=ref.get("forecast_id") if isinstance(ref,dict) else None
            f=visible_f.get(fid)
            if not f:
                entries.append({"forecast_id":fid,"status":"FORECAST_MISSING_OR_NOT_VISIBLE"});continue
            try:
                decision_cutoff=_utc(d.get("information_cutoff") or d.get("decision_at"))
                issued=_utc(f.get("issued_at") or f.get("forecast_at") or f.get("created_at"))
            except (TypeError,ValueError): issues.append("DECISION_FORECAST_TIME_INVALID");continue
            if issued>decision_cutoff:
                issues.append("FORECAST_AFTER_DECISION_CUTOFF")
                entries.append({"forecast_id":fid,"status":"CAUSAL_LINK_BLOCKED"});continue
            linked_forecasts.add(fid)
            matched=sorted(outcome_by_forecast.get(fid,[]),key=lambda o:(o.get("horizon_bars",0),o.get("outcome_id","")))
            entries.append({"forecast_id":fid,"forecast_type":f.get("forecast_type"),
              "horizon":f.get("horizon") or f.get("horizon_bars"),"outcomes":matched,
              "status":"OUTCOMES_LINKED" if matched else "OUTCOME_PENDING"})
            linked_outcomes.update(o.get("outcome_id") for o in matched)
        rows.append({"decision_id":did,"decision_type":d.get("decision_type"),
          "instrument":d.get("instrument"),"direction":d.get("direction"),
          "forecast_links":entries,"status":"LINKED" if entries else "NO_FORECAST_LINKS"})

    # Outcome labels are descriptive only. Aggregate by horizon/status without
    # conflating classification outcomes with realized trading returns.
    groups=defaultdict(list)
    for fid,items in outcome_by_forecast.items():
        f=visible_f.get(fid,{})
        for o in items:
            key=(str(f.get("timeframe","UNKNOWN")),str(f.get("horizon") or f.get("horizon_bars") or "UNKNOWN"),str(o.get("outcome_status") or o.get("status") or "UNCLASSIFIED"))
            groups[key].append(o)
    strata=[{"timeframe":k[0],"horizon":k[1],"outcome_status":k[2],"count":len(v)} for k,v in sorted(groups.items())]
    payload={"schema_version":SCHEMA,"as_of":cutoff.isoformat(),"decision_count":len(visible_d),
      "forecast_count_visible":len(visible_f),"outcome_count_visible":len(visible_o),
      "decisions":rows,"strata":strata,"linked_forecast_count":len(linked_forecasts),
      "linked_outcome_count":len(linked_outcomes),"issues":sorted(set(issues)),
      "status":"AVAILABLE" if visible_d or visible_f or visible_o else "EMPTY",
      "research_only":True,"interpretation":"Outcome labels are market-condition/forecast evaluations, not trading P&L or proof of edge.",
      **DISABLED}
    payload["content_hash"]=hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
    return payload
