"""Composable orchestration for supplied intelligence artifacts (no acquisition/execution)."""
from __future__ import annotations
from .decision_risk_control import evaluate_decision_risk_control
from .operational_integrity_audit import audit_operational_integrity
from .decision_forecast_reconciliation import build_decision_forecast_reconciliation

def run_decision_orchestration(*,as_of,decision,scenario,forecast,risk,integrity=None,operational_inputs=None,reconciliation_roots=None):
 gate=evaluate_decision_risk_control(as_of=as_of,decision=decision,scenario=scenario,forecast=forecast,risk=risk,integrity=integrity)
 op=audit_operational_integrity(**(operational_inputs or {}))
 rec=None
 if reconciliation_roots:
  rec=build_decision_forecast_reconciliation(reconciliation_roots.get("memory_root"),forecast_root=reconciliation_roots.get("forecast_root"),as_of=as_of)
 blockers=list(gate["blockers"])
 if op["status"]!="PASS":blockers.append("OPERATIONAL_INTEGRITY_FAIL")
 if rec and (rec.get("status") != "RECONCILED" or rec.get("issue_count", 0) > 0): blockers.append("LEDGER_RECONCILIATION_REVIEW")
 status="BLOCKED" if blockers else "REVIEW_REQUIRED"
 return {"schema_version":"decision-orchestration/0.1.0","status":status,"as_of":as_of,"gate":gate,"operational_integrity":op,"reconciliation":rec,"blockers":sorted(set(blockers)),"execution_authorized":False,"order_submission_allowed":False,"limitations":["Orchestrates provided artifacts only; no live data refresh, order, or autonomous trade decision."]}
