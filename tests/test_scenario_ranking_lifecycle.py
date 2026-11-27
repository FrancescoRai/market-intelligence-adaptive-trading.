from market_intelligence.scenario_ranking_engine import rank_conditional_scenarios

def _bundle():
    return {"schema_version":"conditional-scenarios/0.1.0","as_of":"2026-11-27T10:00:00Z","candidates":[
      {"scenario_id":"a","direction":"BULLISH","timeframe":"H1","scenario_type":"BREAK","trigger":{"condition":"close_above","level":1},"invalidation":{"condition":"close_below","level":0},"status":"CONDITIONAL_ONLY","evidence":[{"quantitative_confluence":{"scenario_alignment":"SUPPORTIVE"}}]},
      {"scenario_id":"b","direction":"BEARISH","timeframe":"H1","scenario_type":"BREAK","trigger":{"condition":"close_below","level":0},"invalidation":{"condition":"close_above","level":1},"status":"CONDITIONAL_ONLY","evidence":[{}]}
    ]}

def test_lifecycle_status_modifies_ranking_and_records_reason():
    r=rank_conditional_scenarios(_bundle(),as_of="2026-11-27T10:00:00Z",lifecycle_by_scenario={"a":{"status":"CONDITION_MET"},"b":{"status":"INVALIDATED"}})
    rows={x["scenario_id"]:x for x in r["ranked_candidates"]}
    assert rows["a"]["lifecycle_adjustment"]==10
    assert rows["a"]["lifecycle_status"]=="CONDITION_MET"
    assert rows["b"]["ranking_score"]==0
    assert rows["b"]["lifecycle_adjustment"]==-100
    assert r["execution_authorized"] is False

def test_future_timeframe_evidence_excluded_and_lifecycle_absence_neutral():
    r=rank_conditional_scenarios(_bundle(),as_of="2026-11-27T10:00:00Z",evidence_by_timeframe={"H1":{"score":1,"available_at":"2026-11-27T11:00:00Z"}})
    row=r["ranked_candidates"][0]
    assert row["timeframe_evidence_score"] is None
    assert row["lifecycle_status"] is None
