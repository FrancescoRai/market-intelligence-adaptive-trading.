from src.market_intelligence.portfolio_risk_guard import evaluate_portfolio_risk

def test_limits_block_overexposure():
 r=evaluate_portfolio_risk(positions=[{"symbol":"EURUSD","signed_notional_account_currency":7000,"risk_amount_account_currency":150},{"symbol":"GBPUSD","signed_notional_account_currency":6000,"risk_amount_account_currency":150}],account_equity=10000,as_of="2026-01-01T00:00:00Z",limits={"max_gross_notional_equity_multiple":1,"max_net_notional_equity_multiple":1,"max_open_risk_equity_fraction":.02,"max_symbol_gross_equity_multiple":1})
 assert r["status"]=="BLOCKED"
 assert "GROSS_EXPOSURE_LIMIT" in r["blockers"]
 assert "OPEN_RISK_LIMIT" in r["blockers"]

def test_within_limits_pass():
 r=evaluate_portfolio_risk(positions=[{"symbol":"A","signed_notional_account_currency":500,"risk_amount_account_currency":10}],account_equity=10000,as_of="2026-01-01T00:00:00Z",limits={"max_gross_notional_equity_multiple":1,"max_net_notional_equity_multiple":1,"max_open_risk_equity_fraction":.02,"max_symbol_gross_equity_multiple":1})
 assert r["status"]=="PASS"


def test_invalid_limit_fails_closed_without_crashing():
 r=evaluate_portfolio_risk(positions=[],account_equity=10000,as_of="x",limits={"max_gross_notional_equity_multiple":"bad"})
 assert r["status"]=="BLOCKED"
 assert "INVALID_LIMIT:max_gross_notional_equity_multiple" in r["blockers"]


def test_boolean_equity_and_limit_fail_closed():
 r=evaluate_portfolio_risk(positions=[],account_equity=True,as_of="x",limits={"max_gross_notional_equity_multiple":True})
 assert r["status"]=="BLOCKED"
 assert "INVALID_EQUITY" in r["blockers"]
 assert "INVALID_LIMIT:max_gross_notional_equity_multiple" in r["blockers"]


def test_non_mapping_limits_fail_closed():
 r=evaluate_portfolio_risk(positions=[],account_equity=10000,as_of="x",limits=None)
 assert r["status"]=="BLOCKED"
 assert "LIMITS_NOT_MAPPING" in r["blockers"]


def test_missing_policy_limits_returns_incomplete():
 r=evaluate_portfolio_risk(positions=[],account_equity=10000,as_of="2026-01-01T00:00:00Z",limits={})
 assert r["status"]=="INCOMPLETE"
 assert len(r["missing_policy_limits"])==4
