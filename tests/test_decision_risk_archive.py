import json,pytest
from market_intelligence.decision_risk_bridge import build_decision_risk_bridge
from market_intelligence.decision_risk_archive import persist_bridge,load_bridge
def packet():
 d={"decision_id":"d","instrument":"EURUSD","decision_type":"TRADE_CANDIDATE"}
 r={"classification":"PASS_FOR_RISK_REVIEW","execution_authorized":False,"risk_review_summary":{"classification":"PASS_FOR_RISK_REVIEW","blocked_components":[],"reason_codes":[]}}
 return build_decision_risk_bridge(decision=d,risk_review=r,as_of="2026-11-26T00:00:00Z")
def test_archive_idempotent_and_integrity(tmp_path):
 p=packet();a=persist_bridge(tmp_path,p);b=persist_bridge(tmp_path,p)
 assert a["created"] and not b["created"] and load_bridge(a["path"])==p
 obj=json.loads(open(a["path"]).read());obj["status"]="TAMPERED";open(a["path"],"w").write(json.dumps(obj))
 with pytest.raises(ValueError):load_bridge(a["path"])
