from src.market_intelligence.runtime_completion_audit import audit_runtime_packet
def test_missing_fields_not_pass():
 r=audit_runtime_packet({"packet_hash":"x"})
 assert r["status"]=="INCOMPLETE"
 assert "data_quality" in r["missing_or_not_proven"]
def test_complete_requires_risk_and_execution_off():
 p={"runtime_input_preflight":{"status":"PASS"},"quality_veto":{"status":"PASS"},"context_freshness":{"status":"PASS"},"scenarios":{"candidates":[{"id":"s"}]},"decision_assessment":{"classification":"NO_TRADE"},"risk_review":{"status":"PASS_FOR_SHADOW_REVIEW"},"conditional_forecasts":{"status":"OK"},"decision_memory":{"status":"RECORDED_AND_READ_BACK"},"methodology_coverage":{"status":"PASS"},"portfolio_risk_guard":{"status":"PASS"},"portfolio_stress":{"status":"PASS"},"packet_hash":"a"*64,"execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
 assert audit_runtime_packet(p)["status"]=="REVIEW_COMPLETE"
def test_execution_flags_fail():
 p={"execution_authorized":True,"order_submission_allowed":False,"live_trading_enabled":False}
 assert "execution_disabled" in audit_runtime_packet(p)["missing_or_not_proven"]
