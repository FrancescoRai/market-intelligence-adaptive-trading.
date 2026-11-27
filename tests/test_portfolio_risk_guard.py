from src.market_intelligence.portfolio_risk_guard import evaluate_portfolio_risk

def test_limits_block_overexposure():
 r=evaluate_portfolio_risk(positions=[{"symbol":"EURUSD","signed_notional_account_currency":7000,"risk_amount_account_currency":150},{"symbol":"GBPUSD","signed_notional_account_currency":6000,"risk_amount_account_currency":150}],account_equity=10000,as_of="2026-01-01T00:00:00Z",limits={"max_gross_notional_equity_multiple":1,"max_open_risk_equity_fraction":.02})
 assert r["status"]=="BLOCKED"
 assert "GROSS_EXPOSURE_LIMIT" in r["blockers"]
 assert "OPEN_RISK_LIMIT" in r["blockers"]

def test_within_limits_pass():
 r=evaluate_portfolio_risk(positions=[{"symbol":"A","signed_notional_account_currency":500,"risk_amount_account_currency":10}],account_equity=10000,as_of="x",limits={"max_gross_notional_equity_multiple":1,"max_open_risk_equity_fraction":.02})
 assert r["status"]=="PASS"
