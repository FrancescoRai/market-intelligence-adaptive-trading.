from market_intelligence.scenario_regime_cohorts import summarize_regime_cohorts

def test_regime_cohorts_group_and_mark_unavailable():
    a={"records":[{"timeframe":"H1","horizon_bars":3,"direction":"BULLISH","directional_alignment":True,"directional_change_pct":0.5},{"timeframe":"H1","horizon_bars":3,"direction":"BULLISH","directional_alignment":False,"directional_change_pct":-0.2}]}
    r=summarize_regime_cohorts(a,regime_by_timeframe={"H1":"TREND"})
    assert r["cohort_count"]==1 and r["cohorts"][0]["sample_count"]==2
    assert r["cohorts"][0]["regime"]=="TREND"
    missing=summarize_regime_cohorts(a)
    assert missing["cohorts"][0]["regime"]=="REGIME_UNAVAILABLE"
