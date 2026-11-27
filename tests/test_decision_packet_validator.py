from market_intelligence.decision_packet_validator import validate_decision_packet
def test_valid_packet_and_fail_closed():
 p={"instrument":"X","as_of":"2026-01-01T00:00:00Z","data_quality":True,"risk":{"passed":True},"scenarios":[{"id":"s"}],"decision":"NO_TRADE","decision_reason":"unclear"}
 assert validate_decision_packet(p)["valid"]
 p["execution_authorized"]=True
 assert not validate_decision_packet(p)["valid"]
def test_missing_and_bad_decision():
 assert not validate_decision_packet({"decision":"BUY"})["valid"]
