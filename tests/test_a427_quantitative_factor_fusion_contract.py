"""A427 contract checks; intentionally not executed during remote development."""
from market_intelligence.scenario_ranking_engine import rank_conditional_scenarios

def test_factor_alignment_component_is_bounded_and_present():
    bundle={"schema_version":"conditional-scenarios/0.1.0","as_of":"2026-01-01T00:00:00Z","candidates":[
      {"scenario_id":"s","direction":"BULLISH","timeframe":"H1","scenario_type":"BREAKOUT_CONFIRMATION",
       "trigger":{"condition":"x"},"invalidation":{"condition":"y"},"status":"CONDITIONAL_ONLY",
       "evidence":[{"quantitative_context":{"ema20_distance":1,"ema50_distance":2,"macd_histogram":3,"rolling_vwap_distance":4}}]}]}
    out=rank_conditional_scenarios(bundle,as_of="2026-01-01T00:00:00Z")
    row=out["ranked_candidates"][0]
    assert -6 <= row["ranking_components"]["quantitative_factor_alignment"] <= 6
    assert row["ranking_components"]["quantitative_factor_coverage"] == 4

