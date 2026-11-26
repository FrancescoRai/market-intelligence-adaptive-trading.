from market_intelligence.operational_readiness import assess_operational_readiness
def test_unknown_required_blocks():
 r=assess_operational_readiness(as_of="2026-11-26T12:00:00Z",checks=[{"name":"tests","status":"UNKNOWN"}]);assert r["status"]=="NOT_READY"
def test_not_applicable_optional():
 r=assess_operational_readiness(as_of="2026-11-26T12:00:00Z",checks=[{"name":"broker-live","status":"NOT_APPLICABLE","required":False}]);assert r["status"]=="REVIEW_ONLY_READY" and not r["live_trading_ready"]
