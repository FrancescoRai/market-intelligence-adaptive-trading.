from market_intelligence.portfolio_shortlist_risk_review import apply_portfolio_risk_budget_review

def review():
 return {"as_of":"2026-11-30T12:00:00Z","selected":[{"instrument":"XAUUSD","opportunity_id":"o1"}]}
def test_missing_risk_input_fails_closed():
 r=apply_portfolio_risk_budget_review(portfolio_review=review(),risk_inputs={},as_of="2026-11-30T12:00:00Z")
 assert r["risk_review_results"][0]["status"]=="BLOCKED"
def test_budget_pass_remains_non_authorizing():
 t="2026-11-30T12:00:00Z"
 inputs={"XAUUSD":{"as_of":t,"equity":1000,"open_risk":10,"proposed_risk":5,"max_risk_fraction":.02,"max_total_risk_fraction":.05}}
 r=apply_portfolio_risk_budget_review(portfolio_review=review(),risk_inputs=inputs,as_of=t)
 row=r["risk_review_results"][0]
 assert row["status"]=="PASS_FOR_RISK_REVIEW"
 assert row["risk_gate"]["execution_authorized"] is False
 assert r["live_trading_enabled"] is False
def test_budget_overrun_blocks():
 t="2026-11-30T12:00:00Z"
 inputs={"XAUUSD":{"as_of":t,"equity":1000,"open_risk":40,"proposed_risk":20,"max_risk_fraction":.02,"max_total_risk_fraction":.05}}
 r=apply_portfolio_risk_budget_review(portfolio_review=review(),risk_inputs=inputs,as_of=t)
 assert r["risk_review_results"][0]["status"]=="BLOCKED"
