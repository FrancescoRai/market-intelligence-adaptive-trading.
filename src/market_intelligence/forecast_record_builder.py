"""Forecast-record builder from reviewed scenarios; caller freezes measurable rules.

This creates auditable forecast ledger records, not trading signals or probabilities.
"""
from __future__ import annotations
from datetime import datetime, timezone
import hashlib, json
from .forecast_ledger import validate_forecast_record, record_forecast


def _utc(value):
    if not isinstance(value,str) or not value.strip():
        raise ValueError("ISO timestamp text required")
    parsed=datetime.fromisoformat(value.replace("Z","+00:00"))
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("timezone-aware timestamps required")
    return parsed.astimezone(timezone.utc).isoformat().replace("+00:00","Z")


def draft_forecast_record(*, instrument, timeframe, model_version, scenario,
                          information_cutoff, issued_at, horizon_start_at,
                          horizon_end_at, evaluation, evidence_graph,
                          methodology_versions=None, assumptions=None):
    """Freeze one scenario and its explicit outcome rule as a validated forecast."""
    if not isinstance(instrument,str) or not instrument.strip():
        raise ValueError("instrument must be a non-empty string")
    if not isinstance(timeframe,str) or not timeframe.strip():
        raise ValueError("timeframe must be a non-empty string")
    if not isinstance(model_version,str) or not model_version.strip():
        raise ValueError("model_version must be a non-empty string")
    if not isinstance(evidence_graph,dict):
        raise ValueError("evidence_graph must be an object")
    if not isinstance(evidence_graph.get("nodes"),list):
        raise ValueError("evidence_graph.nodes must be a list")
    cutoff=_utc(information_cutoff)
    issued=_utc(issued_at)
    graph_cutoff=_utc(evidence_graph.get("as_of"))
    if datetime.fromisoformat(graph_cutoff.replace("Z","+00:00"))>datetime.fromisoformat(cutoff.replace("Z","+00:00")):
        raise ValueError("graph contains a later cutoff than forecast information cutoff")
    if not isinstance(scenario,dict):
        raise ValueError("scenario object required")
    frozen_scenario={}
    for key in ("scenario_id","hypothesis","statement","trigger","invalidation"):
        value=scenario.get(key)
        if value is None or value=="" or value==[] or value=={}:
            raise ValueError(f"scenario requires {key}")
        frozen_scenario[key]=value
    try:
        json.dumps(frozen_scenario,sort_keys=True,ensure_ascii=False,allow_nan=False)
    except (TypeError,ValueError) as exc:
        raise ValueError("scenario must be finite canonical JSON") from exc

    refs=[];seen=set()
    for node in evidence_graph["nodes"]:
        if not isinstance(node,dict):
            raise ValueError("evidence graph nodes must be objects")
        evidence_id=node.get("node_id")
        if not isinstance(evidence_id,str) or not evidence_id.strip():
            raise ValueError("evidence graph nodes require node_id")
        if evidence_id in seen:
            continue
        available=_utc(node.get("available_at"))
        if datetime.fromisoformat(available.replace("Z","+00:00"))<=datetime.fromisoformat(cutoff.replace("Z","+00:00")):
            refs.append({"evidence_id":evidence_id,"available_at":available})
            seen.add(evidence_id)
    if not refs:
        raise ValueError("forecast requires at least one cutoff-valid evidence reference")
    identity={"instrument":instrument.strip().upper(),"timeframe":timeframe.strip().upper(),"scenario":frozen_scenario,
      "cutoff":cutoff,"horizon_end":_utc(horizon_end_at),"model":model_version.strip(),
      "evaluation":evaluation}
    try:
        digest=hashlib.sha256(json.dumps(identity,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode("utf-8")).hexdigest()[:32]
    except (TypeError,ValueError) as exc:
        raise ValueError("forecast identity must be finite canonical JSON") from exc
    record={"schema_version":"forecast-record/0.1.0","forecast_id":"fc_"+digest,
      "record_type":"FORECAST","instrument":instrument.strip().upper(),"timeframe":timeframe.strip().upper(),
      "model_version":model_version.strip(),"information_cutoff":cutoff,"issued_at":issued,
      "horizon_start_at":_utc(horizon_start_at),"horizon_end_at":_utc(horizon_end_at),
      "scenario":frozen_scenario,"evaluation":evaluation,"evidence_refs":refs,
      "methodology_versions":methodology_versions or {},"assumptions":assumptions or [],
      "limitations":["Scenario record is not a trade recommendation.","Outcome rule is a measurable threshold proxy, not a path or profitability evaluation.","No probability is assigned."]}
    return validate_forecast_record(record)


def persist_forecast_draft(root, **kwargs):
    record=draft_forecast_record(**kwargs)
    path=record_forecast(root,record)
    return {"forecast_id":record["forecast_id"],"record_path":str(path),
            "record_type":"FORECAST","status":"PERSISTED_IMMUTABLY",
            "probability":"NOT_ASSIGNED"}
