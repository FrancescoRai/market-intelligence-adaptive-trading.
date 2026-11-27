from market_intelligence.decision_packet_validator import validate_decision_packet
def packet():
 return {"instrument":"EURUSD","as_of":"2026-01-01T00:00:00Z","data_quality":True,"risk":{"passed":True},"scenarios":[{"scenario_id":"s"}],"decision":"WAIT"}
def test_valid_packet_and_safe_flags():
 r=validate_decision_packet(packet());assert r["valid"] and not r["execution_authorized"]
def test_missing_and_bad_timestamp_fail():
 p=packet();p["as_of"]="bad";assert not validate_decision_packet(p)["valid"]
 p=packet();del p["risk"];assert not validate_decision_packet(p)["valid"]
def test_risk_and_scenario_types_fail():
 p=packet();p["risk"]={"passed":False};assert not validate_decision_packet(p)["valid"]
 p=packet();p["scenarios"]=[None];assert not validate_decision_packet(p)["valid"]
def test_nonfinite_probability_and_execution_flags_fail():
 for x in (float("nan"),float("inf"),True,-.1,1.1):
  p=packet();p["probability"]=x;assert not validate_decision_packet(p)["valid"]
 p=packet();p["live_trading_enabled"]=True;assert not validate_decision_packet(p)["valid"]
 p=packet();p["order_submission_allowed"]=True;assert not validate_decision_packet(p)["valid"]
def test_no_trade_reason_required():
 p=packet();p["decision"]="NO_TRADE";assert not validate_decision_packet(p)["valid"]
 p["decision_reason"]="data gap";assert validate_decision_packet(p)["valid"]


def test_decision_audit_packet_builder_shape_is_supported():
 from src.market_intelligence.decision_audit_packet import build_decision_packet
 packet=build_decision_packet(instrument="EURUSD",as_of="2026-01-01T00:00:00+00:00",market_context={},scenarios=[{"id":"s"}],readiness={"analysis_allowed":True},risk_checks={"passed":True})
 result=validate_decision_packet(packet)
 assert result["valid"],result["errors"]

def test_audit_packet_hash_tampering_detected():
 from src.market_intelligence.decision_audit_packet import build_decision_packet
 packet=build_decision_packet(instrument="EURUSD",as_of="2026-01-01T00:00:00+00:00",market_context={},scenarios=[{"id":"s"}],readiness={"analysis_allowed":True},risk_checks={"passed":True})
 packet["instrument"]="USDJPY"
 result=validate_decision_packet(packet)
 assert "packet_hash mismatch" in result["errors"]
