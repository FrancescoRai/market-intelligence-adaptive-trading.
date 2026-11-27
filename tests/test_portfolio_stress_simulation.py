from src.market_intelligence.portfolio_stress_simulation import stress_portfolio

def test_partial_coverage_and_signed_pnl():
 r=stress_portfolio([{"factor":"EURUSD","signed_exposure":10000},{"factor":"GOLD","signed_exposure":2000}],[{"scenario_id":"riskoff","factor_shocks":{"EURUSD":-.02}}],as_of="x")
 s=r["scenarios"][0]
 assert s["estimated_pnl"]==-200
 assert s["coverage_status"]=="PARTIAL"
 assert s["uncovered_factors"]==["GOLD"]
