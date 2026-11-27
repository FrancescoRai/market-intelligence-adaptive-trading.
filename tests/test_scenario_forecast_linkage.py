from market_intelligence.scenario_forecast_linkage import link_scenarios_to_forecasts

def test_links_same_timeframe_without_promoting_forecast():
 cutoff="2026-11-27T10:00:00+00:00"
 s={"schema_version":"conditional-scenarios/0.1.0","as_of":cutoff,"candidates":[{"scenario_id":"s1","timeframe":"H1","direction":"BULLISH"}]}
 f={"schema_version":"conditional-forecasts/0.1.0","as_of":cutoff,"forecasts":[{"forecast_id":"f1","timeframe":"H1","issued_at":cutoff,"horizon":"1_BAR","directional_bias":"BULLISH","conditional_range":{"lower":1,"upper":2}}]}
 out=link_scenarios_to_forecasts(s,f,as_of=cutoff)
 assert out["links"][0]["forecast_associations"][0]["directional_comparison"]=="ALIGNED"
 assert out["execution_authorized"] is False

def test_invalidated_scenario_is_marked_excluded():
 cutoff="2026-11-27T10:00:00+00:00"
 s={"schema_version":"conditional-scenarios/0.1.0","as_of":cutoff,"candidates":[{"scenario_id":"s1","timeframe":"H1","direction":"BEARISH"}]}
 f={"schema_version":"conditional-forecasts/0.1.0","as_of":cutoff,"forecasts":[]}
 out=link_scenarios_to_forecasts(s,f,{"s1":{"status":"INVALIDATED"}},as_of=cutoff)
 assert out["links"][0]["status"]=="LIFECYCLE_EXCLUDED"
 assert out["links"][0]["scenario_excluded_from_review"]
