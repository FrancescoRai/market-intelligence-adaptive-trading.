from market_intelligence.portfolio_risk_gate import evaluate_risk
def test_budgets():
 assert evaluate_risk(equity=10000,open_risk=100,proposed_risk=100,max_risk_fraction=.02,max_total_risk_fraction=.03)["passed"]
 assert not evaluate_risk(equity=10000,open_risk=300,proposed_risk=100,max_risk_fraction=.02,max_total_risk_fraction=.03)["passed"]
def test_invalid_equity():
 assert not evaluate_risk(equity=0,open_risk=0,proposed_risk=1,max_risk_fraction=.1,max_total_risk_fraction=.1)["passed"]
def test_nonfinite_and_boolean_fail_closed():
 for bad in (float("nan"),float("inf"),True):
  assert not evaluate_risk(equity=bad,open_risk=0,proposed_risk=1,max_risk_fraction=.1,max_total_risk_fraction=.1)["passed"]
def test_exposure_mapping_and_limits_validated():
 assert not evaluate_risk(equity=100,open_risk=0,proposed_risk=1,max_risk_fraction=.1,max_total_risk_fraction=.1,exposure_by_asset={"X":float("nan")})["passed"]
 assert not evaluate_risk(equity=100,open_risk=0,proposed_risk=1,max_risk_fraction=.1,max_total_risk_fraction=.1,exposure_by_asset={"X":2},asset_limits={"X":1})["passed"]
 assert not evaluate_risk(equity=100,open_risk=0,proposed_risk=1,max_risk_fraction=1.1,max_total_risk_fraction=.1)["passed"]
