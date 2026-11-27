from market_intelligence.scenario_ranking_engine import rank_conditional_scenarios

def test_ranking_prefers_complete_supported_candidate_and_never_probability():
    candidates=[
      {"scenario_id":"B","direction":"BULLISH","timeframe":"H1","scenario_type":"BREAKOUT_CONFIRMATION","status":"CONDITIONAL_ONLY","trigger":{"condition":"close_above"},"invalidation":{"condition":"close_below"},"evidence":[{"quantitative_confluence":{"scenario_alignment":"SUPPORTIVE"}}]},
      {"scenario_id":"A","direction":"BEARISH","timeframe":"H4","scenario_type":"BREAKDOWN_CONFIRMATION","status":"CONDITIONAL_ONLY","trigger":{"condition":"close_below"},"invalidation":None,"evidence":[{"quantitative_confluence":{"scenario_alignment":"CONFLICTING"}}]}
    ]
    bundle={"schema_version":"conditional-scenarios/0.1.0","as_of":"2026-11-27T12:00:00Z","candidates":candidates}
    out=rank_conditional_scenarios(bundle,as_of=bundle["as_of"],evidence_by_timeframe={"H1":{"score":.8,"available_at":"2026-11-27T11:00:00Z"},"H4":{"score":.8,"available_at":"2026-11-27T13:00:00Z"}})
    assert out["ranked_candidates"][0]["scenario_id"]=="B"
    assert out["ranked_candidates"][0]["ranking_score"]>out["ranked_candidates"][1]["ranking_score"]
    assert all(x["probability"] is None for x in out["ranked_candidates"])
    assert out["execution_authorized"] is False

def test_future_timeframe_evidence_is_not_used():
    bundle={"schema_version":"conditional-scenarios/0.1.0","as_of":"2026-11-27T12:00:00Z","candidates":[{"scenario_id":"x","direction":"BULLISH","timeframe":"H1","scenario_type":"BREAKOUT","trigger":{},"invalidation":{},"evidence":[{}]}]}
    out=rank_conditional_scenarios(bundle,as_of=bundle["as_of"],evidence_by_timeframe={"H1":{"score":1,"available_at":"2026-11-27T13:00:00Z"}})
    row=out["ranked_candidates"][0]
    assert row["timeframe_evidence_score"] is None
    assert row["ranking_components"]["timeframe_alignment"]==0

def test_empty_candidates_is_valid_empty_ranking():
    bundle={"schema_version":"conditional-scenarios/0.1.0","as_of":"2026-11-27T12:00:00Z","candidates":[]}
    out=rank_conditional_scenarios(bundle,as_of=bundle["as_of"])
    assert out["candidate_count"]==0
