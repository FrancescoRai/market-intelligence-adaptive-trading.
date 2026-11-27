from market_intelligence.decision_outcome_attribution import attribute_shadow_decisions

def test_decision_attribution_immature_and_mature():
    d=[{"decision_id":"d1","as_of":"2026-11-27T10:00:00Z","classification":"TRADE_CANDIDATE","direction":"BULLISH","timeframe":"H1","reference_price":100}]
    bars={"H1":[{"time":"2026-11-27T11:00:00Z","close":101},{"time":"2026-11-27T12:00:00Z","close":99}]}
    r=attribute_shadow_decisions(d,bars_by_timeframe=bars,as_of="2026-11-27T12:00:00Z",horizons=(1,3))
    assert r["records"][0]["status"]=="MATURE" and r["records"][0]["alignment"] is True
    assert r["records"][1]["status"]=="IMMATURE"

def test_future_decisions_skipped():
    d=[{"decision_id":"future","as_of":"2026-11-27T13:00:00Z","timeframe":"H1","reference_price":100}]
    r=attribute_shadow_decisions(d,{},as_of="2026-11-27T12:00:00Z")
    assert r["skipped"][0]["reason"]=="DECISION_AFTER_CUTOFF"
