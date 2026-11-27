from market_intelligence.research_feedback_packet import build_feedback_packet
def test_packet_hash_present():
 r=build_feedback_packet(decision={"id":"d"},outcome={},methodology_attribution={},error_labels=[],as_of="2026-11-27T12:00:00Z")
 assert r["packet_hash"]
