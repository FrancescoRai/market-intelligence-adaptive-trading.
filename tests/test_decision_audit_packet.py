from market_intelligence.decision_audit_packet import build_decision_packet
def test_blocked_and_hash_stable():
 args=dict(instrument="XAUUSD",as_of="2026-01-01T00:00:00Z",market_context={},scenarios=[],readiness={"analysis_allowed":False},risk_checks={"passed":False})
 a=build_decision_packet(**args);b=build_decision_packet(**args)
 assert a["packet_hash"]==b["packet_hash"] and a["decision_status"]=="BLOCKED"
 assert a["execution_authorized"] is False
