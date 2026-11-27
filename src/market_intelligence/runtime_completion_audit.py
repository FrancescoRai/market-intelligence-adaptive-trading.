"""Explicit runtime completion/readiness audit; absence is never treated as PASS."""
from __future__ import annotations
def audit_runtime_packet(packet):
 if not isinstance(packet,dict):return {"status":"BLOCKED","blockers":["PACKET_NOT_OBJECT"],"execution_authorized":False}
 checks={
 "input_preflight":packet.get("runtime_input_preflight",{}).get("status")=="PASS",
 "data_quality":packet.get("quality_veto",{}).get("status") in {"PASS","PASS_WITH_WARNINGS"},
 "context_freshness":packet.get("context_freshness",{}).get("status")=="PASS",
 "scenario_candidates":bool(packet.get("scenarios",{}).get("candidates")),
 "decision_assessment":isinstance(packet.get("decision_assessment"),dict),
 "risk_review":isinstance(packet.get("risk_review"),dict),
 "forecast_output":isinstance(packet.get("conditional_forecasts"),dict),
 "decision_memory":isinstance(packet.get("decision_memory"),dict),
 "methodology_evidence":packet.get("methodology_coverage",{}).get("status") not in {"NOT_RUN",""},
 "portfolio_risk_inputs":packet.get("portfolio_risk_guard",{}).get("status")!="NOT_RUN",
 "stress_inputs":packet.get("portfolio_stress",{}).get("status")!="NOT_RUN",
 "packet_hash":isinstance(packet.get("packet_hash"),str) and len(packet.get("packet_hash"))==64}
 missing=[k for k,v in checks.items() if not v]
 return {"schema_version":"runtime-completion-audit/0.1.0","status":"INCOMPLETE" if missing else "REVIEW_COMPLETE","checks":checks,"missing_or_not_proven":missing,"completion_percentage":round(100*(len(checks)-len(missing))/len(checks),2),"interpretation":"REVIEW_COMPLETE means packet checks are present; it is not strategy validation or execution authorization.","execution_authorized":False}
