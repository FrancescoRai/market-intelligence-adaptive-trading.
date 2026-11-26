from market_intelligence.unified_decision_pipeline import build_unified_decision
def test_unified_decision_requires_valid_input_and_is_review_only():
 packet=build_unified_decision(intelligence={"instrument":"EURUSD","as_of":"2026-01-01T00:00:00Z","status":"PASS","lineage_verification":{"status":"PASS"}},decision_assessment={"decision_id":"d1","classification":"TRADE_CANDIDATE"},as_of="2026-01-01T00:00:00Z")
 assert packet["status"]=="DECISION_REVIEW_READY"
 assert packet["execution_authorized"] is False and packet["order_submission_allowed"] is False
def test_unified_decision_fail_closed():
 packet=build_unified_decision(intelligence={},decision_assessment={},as_of="bad")
 assert packet["status"]=="BLOCKED" and packet["blockers"]
