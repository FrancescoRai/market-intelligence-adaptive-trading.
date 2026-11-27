from market_intelligence.decision_stability_monitor import monitor_decision_stability
def test_stability_detects_flip():
 r=monitor_decision_stability([{"as_of":"2026-11-27T10:00:00Z","decision_id":"1","directional_bias":"BULLISH"},{"as_of":"2026-11-27T11:00:00Z","decision_id":"2","directional_bias":"BEARISH"}],as_of="2026-11-27T12:00:00Z")
 assert r["records"][-1]["directional_flip"]
