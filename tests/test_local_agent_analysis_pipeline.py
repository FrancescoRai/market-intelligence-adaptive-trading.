from market_intelligence.local_agent_analysis_pipeline import prepare_local_agent_request

def test_request_contract_and_non_invocation():
 r=prepare_local_agent_request({"instrument":"EURUSD","knowledge_evidence":[]})
 assert r["invocation_status"]=="MODEL_NOT_INVOKED" and r["execution_authorized"] is False
 assert "scenarios" in r["expected_output_fields"]
