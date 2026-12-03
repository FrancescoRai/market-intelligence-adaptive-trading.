from market_intelligence.local_agent_analysis_pipeline import prepare_local_agent_request

def test_request_contract_and_non_invocation():
 r=prepare_local_agent_request({"instrument":"EURUSD","knowledge_evidence":[]})
 assert r["invocation_status"]=="MODEL_NOT_INVOKED" and r["execution_authorized"] is False
 assert "scenarios" in r["expected_output_fields"]
 assert "FINAL RESPONSE CONTRACT" in r["system_brief"]

def test_request_registry_collects_only_exact_evidence_ids_and_respects_explicit_empty_set():
 perception={"market_evidence":{"nodes":[{"evidence_id":"market-1"}]},
             "knowledge_evidence":[{"evidence_id":"pdf-1"}]}
 assert prepare_local_agent_request(perception)["evidence_ids"]==["market-1","pdf-1"]
 assert prepare_local_agent_request(perception,evidence_ids=[])["evidence_ids"]==[]
