from src.market_intelligence.runtime_completion_audit import audit_runtime_packet, audit_packet_pre_risk_readiness

def packet():
 return {"runtime_input_preflight":{"status":"PASS"},"quality_veto":{"status":"PASS"},"context_freshness":{"status":"PASS"},"scenarios":{"candidates":[{"id":"s"}]},"decision_assessment":{"classification":"TRADE_CANDIDATE"},"conditional_forecasts":{"status":"OK"},"decision_memory":{"status":"RECORDED_AND_READ_BACK"},"methodology_coverage":{"methodologies":[{"status":"INSUFFICIENT"}]},"portfolio_risk_guard":{"status":"PASS"},"portfolio_stress":{"scenarios":[{"coverage_status":"COMPLETE"}],"invalid_inputs":[]},"execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}

def test_pre_risk_gate_does_not_require_new_review_or_seal():
 p=packet()
 r=audit_packet_pre_risk_readiness(p)
 assert r["status"]=="PRE_RISK_READY"
 assert "risk_review" not in r["checks"] and "packet_hash" not in r["checks"]

def test_final_gate_requires_risk_review_and_seal():
 p=packet();p["risk_review"]={"status":"PASS_FOR_SHADOW_REVIEW"};p["packet_hash"]="a"*64
 assert audit_runtime_packet(p)["status"]=="REVIEW_COMPLETE"
 p.pop("risk_review")
 assert audit_runtime_packet(p)["status"]=="INCOMPLETE"

def test_final_gate_flags_execution():
 p=packet();p["risk_review"]={"status":"PASS_FOR_SHADOW_REVIEW"};p["packet_hash"]="a"*64;p["live_trading_enabled"]=True
 assert "execution_disabled" in audit_runtime_packet(p)["missing_or_not_proven"]

 
def test_missing_methodology_report_does_not_pass():
 p=packet();p["risk_review"]={"status":"PASS_FOR_SHADOW_REVIEW"};p["packet_hash"]="a"*64
 p["methodology_coverage"]={"status":"PASS"}
 assert "methodology_evidence" in audit_runtime_packet(p)["missing_or_not_proven"]

def test_partial_or_missing_stress_coverage_does_not_pass():
 p=packet();p["risk_review"]={"status":"PASS_FOR_SHADOW_REVIEW"};p["packet_hash"]="a"*64
 p["portfolio_stress"]={"scenarios":[{"coverage_status":"PARTIAL"}],"invalid_inputs":[]}
 assert "stress_inputs" in audit_runtime_packet(p)["missing_or_not_proven"]
