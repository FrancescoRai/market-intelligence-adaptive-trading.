from market_intelligence.local_agent_perception import build_local_agent_perception,render_local_agent_system_brief

def test_perception_bundle_has_guardrails_and_hash():
 packet={"instrument":"EURUSD","as_of":"2026-01-01T00:00:00Z","context":{"x":1}}
 bundle=build_local_agent_perception(runtime_packet=packet,knowledge_evidence=[{"evidence_id":"E1","text":"rule","verified":True}])
 assert bundle["bundle_hash"] and bundle["execution_authorized"] is False
 assert bundle["knowledge_evidence"][0]["evidence_id"]=="E1"
 assert "never place orders" in render_local_agent_system_brief(bundle).lower()
