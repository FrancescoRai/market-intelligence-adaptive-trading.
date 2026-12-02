from market_intelligence.decision_risk_bridge import build_decision_risk_bridge
def test_bridge_pass_only_shadow_review():
 d={"decision_id":"d1","instrument":"EURUSD","decision_type":"TRADE_CANDIDATE"}
 r={"classification":"PASS_FOR_RISK_REVIEW","execution_authorized":False,"as_of":"2026-11-25T23:59:00Z","risk_review_summary":{"classification":"PASS_FOR_RISK_REVIEW","blocked_components":[],"reason_codes":[]}}
 x=build_decision_risk_bridge(decision=d,risk_review=r,as_of="2026-11-26T00:00:00Z")
 assert x["status"]=="PASS_FOR_SHADOW_REVIEW" and x["execution_authorized"] is False
def test_bridge_fail_closed():
 d={"decision_id":"d1","instrument":"EURUSD","decision_type":"TRADE_CANDIDATE"}
 r={"classification":"BLOCKED","execution_authorized":False,"risk_review_summary":{"classification":"BLOCKED","blocked_components":["daily_loss"],"reason_codes":[]}}
 x=build_decision_risk_bridge(decision=d,risk_review=r,as_of="2026-11-26T00:00:00Z")
 assert x["status"]=="BLOCKED"
