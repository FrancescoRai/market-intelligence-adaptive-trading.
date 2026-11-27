from market_intelligence.scenario_outcome_attribution import attribute_scenario_outcomes

def test_attribution_is_cutoff_aware_and_directional():
 cutoff="2026-11-27T12:00:00Z"
 s={"schema_version":"conditional-scenarios/0.1.0","as_of":"2026-11-27T10:00:00Z","candidates":[{"scenario_id":"x","timeframe":"H1","direction":"BULLISH","as_of":"2026-11-27T10:00:00Z","evidence":[{"quantitative_context":{"close":100}}]}]}
 bars=[{"time":"2026-11-27T11:00:00Z","open":100,"high":102,"low":99,"close":101},{"time":"2026-11-27T12:00:00Z","open":101,"high":103,"low":100,"close":102}]
 out=attribute_scenario_outcomes(s,bars_by_timeframe={"H1":bars},as_of=cutoff,horizons=("1_BAR",))
 assert out["results"][0]["status"]=="EVALUATED"
 assert out["results"][0]["directional_endpoint_alignment"]
 assert out["execution_authorized"] is False

def test_unmatured_window_is_not_scored():
 s={"schema_version":"conditional-scenarios/0.1.0","as_of":"2026-11-27T10:00:00Z","candidates":[{"scenario_id":"x","timeframe":"H1","direction":"BEARISH","as_of":"2026-11-27T10:00:00Z","evidence":[{"quantitative_context":{"close":100}}]}]}
 out=attribute_scenario_outcomes(s,bars_by_timeframe={"H1":[]},as_of="2026-11-27T12:00:00Z",horizons=("3_BARS",))
 assert out["results"][0]["status"]=="NOT_MATURE"
