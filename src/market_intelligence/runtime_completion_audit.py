"""Explicit runtime completion/readiness audit; missing or weak states never PASS."""
from __future__ import annotations
def audit_runtime_packet(packet):
 if not isinstance(packet,dict):return {"status":"BLOCKED","blockers":["PACKET_NOT_OBJECT"],"execution_authorized":False}
 checks={
 "input_preflight":packet.get("runtime_input_preflight",{}).get("status")=="PASS",
 "data_quality":packet.get("quality_veto",{}).get("status") in {"PASS","PASS_WITH_WARNINGS"},
 "context_freshness":packet.get("context_freshness",{}).get("status")=="PASS",
 "scenario_candidates":bool(packet.get("scenarios",{}).get("candidates")),
 "decision_assessment":isinstance(packet.get("decision_assessment"),dict) and packet.get("decision_assessment",{}).get("classification") not in {"BLOCKED",""},
 "risk_review":packet.get("risk_review",{}).get("status")=="PASS_FOR_SHADOW_REVIEW",
 "forecast_output":isinstance(packet.get("conditional_forecasts"),dict) and bool(packet.get("conditional_forecasts")),
 "decision_memory":packet.get("decision_memory",{}).get("status")=="RECORDED_AND_READ_BACK",
 "methodology_evidence":packet.get("methodology_coverage",{}).get("status") not in {"NOT_RUN",""},
 "portfolio_risk_inputs":packet.get("portfolio_risk_guard",{}).get("status") not in {"NOT_RUN","BLOCKED"},
 "stress_inputs":packet.get("portfolio_stress",{}).get("status") not in {"NOT_RUN","BLOCKED"},
 "packet_hash":isinstance(packet.get("packet_hash"),str) and len(packet.get("packet_hash"))==64,
 "execution_disabled":packet.get("execution_authorized") is False and packet.get("order_submission_allowed") is False and packet.get("live_trading_enabled") is False}
 missing=[k for k,v in checks.items() if not v]
 return {"schema_version":"runtime-completion-audit/0.2.0","status":"INCOMPLETE" if missing else "REVIEW_COMPLETE","checks":checks,"missing_or_not_proven":missing,"completion_percentage":round(100*(len(checks)-len(missing))/len(checks),2),"interpretation":"Review completeness only; not strategy validation or execution authorization.","execution_authorized":False}
