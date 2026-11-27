from market_intelligence.portfolio_risk_gate import evaluate_risk
def test_budgets():
 assert evaluate_risk(equity=10000,open_risk=100,proposed_risk=100,max_risk_fraction=.02,max_total_risk_fraction=.03)["passed"]
 assert not evaluate_risk(equity=10000,open_risk=300,proposed_risk=100,max_risk_fraction=.02,max_total_risk_fraction=.03)["passed"]
def test_invalid_equity():
 assert not evaluate_risk(equity=0,open_risk=0,proposed_risk=1,max_risk_fraction=.1,max_total_risk_fraction=.1)["passed"]
