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

def test_request_requires_one_cutoff_visible_news_citation():
 perception={"news_evidence":{"items":[{"evidence_id":"NEWS-a"},{"evidence_id":"NEWS-b"}]}}
 request=prepare_local_agent_request(perception)
 assert request["required_news_evidence_ids"]==["NEWS-a","NEWS-b"]
 assert "at least one relevant item" in request["system_brief"]
 empty=prepare_local_agent_request(perception,evidence_ids=[])
 assert empty["required_news_evidence_ids"]==[]
 assert "at least one relevant item" not in empty["system_brief"]

def test_explicit_compacted_evidence_registry_is_authoritative():
 perception={"evidence_registry":["VISIBLE"],"news_evidence":{"items":[{"evidence_id":"VISIBLE"}]},
             "decision_methodology_attribution":{"records":[{"evidence_id":"OMITTED"}]}}
 request=prepare_local_agent_request(perception)
 assert request["evidence_ids"]==["VISIBLE"]
 assert request["required_news_evidence_ids"]==["VISIBLE"]

def test_request_requires_observation_report_when_price_features_are_present():
 perception={"market_state":{"timeframes":{"M15":{"features":[{"close":100.0}]}}}}
 request=prepare_local_agent_request(perception)
 assert request["observations_available"] is True
 assert "Report at least one concrete observed fact" in request["system_brief"]
