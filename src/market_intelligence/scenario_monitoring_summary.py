"""Scenario monitoring dashboard composition over frozen evaluations."""
from __future__ import annotations
import hashlib, json
from .scenario_lifecycle import project_scenario_lifecycle

SCHEMA="scenario-monitoring-summary/0.1.0"
def build_scenario_monitoring_summary(evaluations, *, as_of):
    projection=project_scenario_lifecycle(evaluations,as_of=as_of)
    counts=projection.get("state_counts",{})
    alerts=[]
    for state,count in sorted(counts.items()):
        if count:
            severity="ATTENTION" if state in {"INVALIDATED","HORIZON_EXPIRED_UNRESOLVED","DATA_INSUFFICIENT"} else "INFO"
            alerts.append({"state":state,"count":count,"severity":severity})
    instrument_rollups={}
    for item in projection.get("group_rollups",[]):
        key=item["instrument"]
        aggregate=instrument_rollups.setdefault(key,{"scenario_count":0,"state_counts":{}})
        aggregate["scenario_count"]+=item["scenario_count"]
        for state,count in item["state_counts"].items():
            aggregate["state_counts"][state]=aggregate["state_counts"].get(state,0)+count
    body={"schema_version":SCHEMA,"as_of":projection.get("as_of"),"scenario_count":projection.get("count"),
      "state_counts":counts,"instrument_rollups":[{"instrument":key,**value} for key,value in sorted(instrument_rollups.items())],
      "alerts":alerts,"projection_hash":hashlib.sha256(json.dumps(projection,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest(),
      "status":"MONITORING_ONLY","limitations":["Summary derives from supplied frozen evaluations; it does not refresh market evidence.","Alert severity is operational labeling, not directional or trading advice.","No automatic scenario mutation or execution."],
      "execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
    return body
