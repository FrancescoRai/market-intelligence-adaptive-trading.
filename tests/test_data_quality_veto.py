from market_intelligence.data_quality_veto import evaluate_data_quality_veto
def test_quality_veto_blocks_missing_tf():
 p=evaluate_data_quality_veto({"status":"INSUFFICIENT_DATA","quality":{},"continuity":{},"timeframes":{}},required_timeframes=("M15",))
 assert p["status"]=="BLOCKED" and p["blockers"]
