"""Forecast-record builder from reviewed scenarios; caller freezes measurable rules.

This creates auditable forecast ledger records, not trading signals or probabilities.
"""
from __future__ import annotations
from datetime import datetime, timezone
import hashlib, json
from .forecast_ledger import validate_forecast_record, record_forecast

def _utc(v):
    d=datetime.fromisoformat(v.replace("Z","+00:00"))
    if d.tzinfo is None: raise ValueError("timezone-aware timestamps required")
    return d.astimezone(timezone.utc).isoformat().replace("+00:00","Z")

def draft_forecast_record(*, instrument, timeframe, model_version, scenario,
                          information_cutoff, issued_at, horizon_start_at,
                          horizon_end_at, evaluation, evidence_graph,
                          methodology_versions=None, assumptions=None):
    """Freeze one scenario and its explicit outcome rule as a validated forecast."""
    cutoff=_utc(information_cutoff); issued=_utc(issued_at)
    if datetime.fromisoformat(_utc(evidence_graph.get("as_of")).replace("Z","+00:00"))>datetime.fromisoformat(cutoff.replace("Z","+00:00")):
        raise ValueError("graph contains a later cutoff than forecast information cutoff")
    if not isinstance(scenario,dict): raise ValueError("scenario object required")
    for k in ("scenario_id","hypothesis","statement","trigger","invalidation"):
        if not scenario.get(k): raise ValueError(f"scenario requires {k}")
    refs=[]
    for n in evidence_graph.get("nodes",[]):
        if _utc(n.get("available_at"))<=cutoff:
            refs.append({"evidence_id":n.get("node_id"),"available_at":_utc(n.get("available_at"))})
    identity={"instrument":instrument.upper(),"timeframe":timeframe.upper(),"scenario":scenario,
      "cutoff":cutoff,"horizon_end":_utc(horizon_end_at),"model":model_version,
      "evaluation":evaluation}
    digest=hashlib.sha256(json.dumps(identity,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()[:32]
    record={"schema_version":"forecast-record/0.1.0","forecast_id":"fc_"+digest,
      "record_type":"FORECAST","instrument":instrument.upper(),"timeframe":timeframe.upper(),
      "model_version":model_version,"information_cutoff":cutoff,"issued_at":issued,
      "horizon_start_at":_utc(horizon_start_at),"horizon_end_at":_utc(horizon_end_at),
      "scenario":scenario,"evaluation":evaluation,"evidence_refs":refs,
      "methodology_versions":methodology_versions or {},"assumptions":assumptions or [],
      "limitations":["Scenario record is not a trade recommendation.","Outcome rule is a measurable threshold proxy, not a path or profitability evaluation.","No probability is assigned."]}
    return validate_forecast_record(record)

def persist_forecast_draft(root, **kwargs):
    record=draft_forecast_record(**kwargs)
    path=record_forecast(root,record)
    return {"forecast_id":record["forecast_id"],"record_path":str(path),
            "record_type":"FORECAST","status":"PERSISTED_IMMUTABLY",
            "probability":"NOT_ASSIGNED"}
