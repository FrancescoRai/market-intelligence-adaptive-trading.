from market_intelligence.data_readiness_gate import assess_readiness
def test_fail_closed_and_ready():
 r=assess_readiness(required_domains=["price","macro"],domain_status={"price":{"status":"AVAILABLE","as_of":"2026-01-01T00:00:00Z"}},as_of="2026-01-02T00:00:00Z")
 assert not r["analysis_allowed"]
 r=assess_readiness(required_domains=["price"],domain_status={"price":{"status":"AVAILABLE","as_of":"2026-01-01T00:00:00Z"}},as_of="2026-01-02T00:00:00Z")
 assert r["analysis_allowed"]
def test_future_data_blocked():
 r=assess_readiness(required_domains=["x"],domain_status={"x":{"status":"AVAILABLE","as_of":"2026-02-01T00:00:00Z"}},as_of="2026-01-01T00:00:00Z")
 assert not r["analysis_allowed"]
