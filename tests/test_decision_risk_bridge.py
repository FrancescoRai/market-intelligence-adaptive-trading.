from market_intelligence.decision_risk_bridge import build_bridge
def test_fail_closed():
 r=build_bridge(as_of="t",review={"review_id":"r"},risk_observation={});assert r["status"]=="BLOCKED" and not r["execution_authorized"]
def test_pass_is_non_authorizing():
 r=build_bridge(as_of="t",review={"review_id":"r"},risk_observation={"status":"PASS","hard_veto":False,"data_integrity":"PASS","point_in_time_valid":True});assert r["status"]=="REVIEW_PASS" and r["execution_authorized"] is False
