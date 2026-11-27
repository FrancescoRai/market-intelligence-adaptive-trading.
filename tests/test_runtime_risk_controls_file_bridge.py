import json
from market_intelligence.runtime_risk_controls_file_bridge import review_snapshot_with_controls_file

def test_invalid_controls_fail_before_review(tmp_path):
 f=tmp_path/"controls.json";f.write_text("{}")
 r=review_snapshot_with_controls_file(snapshot_path="missing.json",controls_path=f,expected_account_scope="demo",decision={"classification":"TRADE_CANDIDATE"})
 assert r["status"]=="BLOCKED"
 assert r["execution_authorized"] is False
 assert "RISK_CONTROLS_FILE_INVALID" in r["reason_codes"]
