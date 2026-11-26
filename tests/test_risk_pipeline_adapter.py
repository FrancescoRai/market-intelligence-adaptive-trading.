from market_intelligence.risk_pipeline_adapter import adapt_risk_review
def test_risk_adapter_blocks_missing_or_inadequate_risk():
 p=adapt_risk_review(decision={"decision_id":"d","decision_type":"TRADE_CANDIDATE"},risk_review={},as_of="2026-01-01T00:00:00Z")
 assert p["status"]=="BLOCKED"
 assert p["execution_authorized"] is False
