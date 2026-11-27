from market_intelligence.scenario_monitoring_summary import build_scenario_monitoring_summary

def test_scenario_monitoring_rollup_and_hash():
    ev=[{"scenario_id":"s1","instrument":"XAUUSD","timeframe":"H1","hypothesis":"BULLISH","status":"ACTIVE","as_of":"2026-11-27T09:00:00Z","horizon_minutes":60},
        {"scenario_id":"s2","instrument":"XAUUSD","timeframe":"H1","hypothesis":"BEARISH","status":"INVALIDATED","as_of":"2026-11-27T09:00:00Z","horizon_minutes":60}]
    result=build_scenario_monitoring_summary(ev,as_of="2026-11-27T10:30:00Z")
    assert result["scenario_count"]==2
    assert result["state_counts"]["HORIZON_EXPIRED_UNRESOLVED"]==1
    assert result["state_counts"]["INVALIDATED"]==1
    assert result["projection_hash"]
    assert result["live_trading_enabled"] is False
