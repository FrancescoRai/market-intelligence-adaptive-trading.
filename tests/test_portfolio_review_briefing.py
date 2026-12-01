from market_intelligence.portfolio_review_briefing import build_portfolio_review_briefing

def test_briefing_summarizes_risk_review_and_remains_non_authorizing():
 r=build_portfolio_review_briefing({"as_of":"2026-01-01T00:00:00Z","status":"REVIEW_ONLY","selected":[{"instrument":"XAUUSD","opportunity_id":"o1","score":50,"direction":"LONG","classification":"HIGH_QUALITY"}],"risk_review_results":[{"instrument":"XAUUSD","opportunity_id":"o1","status":"BLOCKED","reason_codes":["risk limit"]}]})
 assert r["risk_review_blocked"]==1
 assert r["execution_authorized"] is False
