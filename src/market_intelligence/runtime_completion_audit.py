"""Explicit runtime completion/readiness audit; missing or weak states never PASS."""
from __future__ import annotations

def _checks(packet, *, include_risk_review=True, include_packet_hash=True):
    checks={
      "input_preflight":packet.get("runtime_input_preflight",{}).get("status")=="PASS",
      "data_quality":packet.get("quality_veto",{}).get("status") in {"PASS","PASS_WITH_WARNINGS"},
      "context_freshness":packet.get("context_freshness",{}).get("status")=="PASS",
      "scenario_candidates":bool(packet.get("scenarios",{}).get("candidates")),
      "decision_assessment":isinstance(packet.get("decision_assessment"),dict) and packet.get("decision_assessment",{}).get("classification") not in {"BLOCKED",""},
      "forecast_output":isinstance(packet.get("conditional_forecasts"),dict) and bool(packet.get("conditional_forecasts")),
      "decision_memory":packet.get("decision_memory",{}).get("status")=="RECORDED_AND_READ_BACK",
      "methodology_evidence":packet.get("methodology_coverage",{}).get("status") not in {"NOT_RUN",""},
      "portfolio_risk_inputs":packet.get("portfolio_risk_guard",{}).get("status") not in {"NOT_RUN","BLOCKED"},
      "stress_inputs":packet.get("portfolio_stress",{}).get("status") not in {"NOT_RUN","BLOCKED"},
      "execution_disabled":packet.get("execution_authorized") is False and packet.get("order_submission_allowed") is False and packet.get("live_trading_enabled") is False,
    }
    if include_risk_review: checks["risk_review"]=packet.get("risk_review",{}).get("status")=="PASS_FOR_SHADOW_REVIEW"
    if include_packet_hash: checks["packet_hash"]=isinstance(packet.get("packet_hash"),str) and len(packet.get("packet_hash"))==64
    return checks

def _report(checks, *, status, schema):
    missing=[k for k,v in checks.items() if not v]
    return {"schema_version":schema,"status":status if not missing else "INCOMPLETE","checks":checks,"missing_or_not_proven":missing,"completion_percentage":round(100*(len(checks)-len(missing))/len(checks),2),"interpretation":"Readiness/completion evidence only; not strategy validation or execution authorization.","execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}

def audit_packet_pre_risk_readiness(packet):
    """Readiness gate before a newly generated risk review; intentionally excludes risk-review result and packet seal."""
    if not isinstance(packet,dict):return {"status":"BLOCKED","blockers":["PACKET_NOT_OBJECT"],"execution_authorized":False}
    checks=_checks(packet,include_risk_review=False,include_packet_hash=False)
    return _report(checks,status="PRE_RISK_READY",schema="runtime-pre-risk-readiness/1.0.0")

def audit_runtime_packet(packet):
    """Final review audit. Risk-review result and packet seal are required."""
    if not isinstance(packet,dict):return {"status":"BLOCKED","blockers":["PACKET_NOT_OBJECT"],"execution_authorized":False}
    checks=_checks(packet,include_risk_review=True,include_packet_hash=True)
    return _report(checks,status="REVIEW_COMPLETE",schema="runtime-completion-audit/1.0.0")
