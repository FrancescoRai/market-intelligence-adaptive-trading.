"""Unified read-only intelligence audit suite, compositing existing reviews."""
from __future__ import annotations
import hashlib,json
from pathlib import Path
from .forecast_ledger_integrity_audit import audit_forecast_ledger
from .forecast_feedback_diagnostics import build_forecast_feedback_diagnostics
from .decision_memory_review import review_decision_memory
from .scenario_monitoring_summary import build_scenario_monitoring_summary
SCHEMA="intelligence-audit-suite/0.1.0"

def run_intelligence_audit_suite(*,instrument,forecast_root,decision_root,scenario_evaluations=None,as_of=None,min_forecast_sample=20):
    forecast=audit_forecast_ledger(root=forecast_root,instrument=instrument)
    feedback=build_forecast_feedback_diagnostics(symbol=instrument,ledger_root=forecast_root,min_records=min_forecast_sample)
    memory=review_decision_memory(root=decision_root,forecast_root=forecast_root,instrument=instrument)
    scenario=None
    if scenario_evaluations is not None:
        if not isinstance(as_of,str) or not as_of.strip():raise ValueError("as_of required with scenario evaluations")
        scenario=build_scenario_monitoring_summary(scenario_evaluations,as_of=as_of)
    sections={"forecast_ledger":forecast,"forecast_feedback":feedback,"decision_memory":memory,"scenario_monitoring":scenario}
    body={"schema_version":SCHEMA,"instrument":instrument.upper(),"as_of":as_of,"sections":sections,
      "section_statuses":{"forecast_ledger":forecast.get("status"),"forecast_feedback":feedback.get("status"),
        "decision_memory":memory.get("status"),"scenario_monitoring":scenario.get("status") if scenario else "NOT_SUPPLIED"},
      "status":"READ_ONLY_AUDIT_COMPOSITE","limitations":["Suite composes read-only diagnostics and lifecycle projections; it does not run data acquisition or generate new market scenarios.","Missing scenario evaluation input is explicitly reported as NOT_SUPPLIED.","Audit completion is not strategy validation, trade authorization or execution."],
      "execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
    body["suite_hash"]=hashlib.sha256(json.dumps(body,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
    return body
