from market_intelligence.shadow_decision_cycle import run_shadow_decision_cycle
def test_shadow_cycle_review_only_blocked_without_risk():
 p=run_shadow_decision_cycle(intelligence={"instrument":"EURUSD","as_of":"2026-01-01T00:00:00Z","status":"PASS","lineage_verification":{"status":"PASS"}},decision_assessment={"decision_id":"d1","classification":"TRADE_CANDIDATE"},risk_review={},as_of="2026-01-01T00:00:00Z")
 assert p["status"]=="BLOCKED"
 assert p["execution_authorized"] is False and p["order_submission_allowed"] is False
