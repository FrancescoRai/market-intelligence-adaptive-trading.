from src.market_intelligence.runtime_completion_audit import audit_runtime_packet
def test_missing_fields_not_pass():
 r=audit_runtime_packet({"packet_hash":"x"})
 assert r["status"]=="INCOMPLETE"
 assert "data_quality" in r["missing_or_not_proven"]
def test_completion_percent():
 r=audit_runtime_packet({})
 assert r["completion_percentage"]==0
