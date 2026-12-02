from market_intelligence.opportunity_engine import assess_opportunities

def _scenario_bundle():
    return {"schema_version":"conditional-scenarios/0.1.0","as_of":"2026-11-30T12:00:00Z","bundle_hash":"b",
      "candidates":[{"scenario_id":"S1","direction":"BULLISH","timeframe":"H1","scenario_type":"BREAKOUT_CONFIRMATION",
        "status":"CONDITIONAL_ONLY","trigger":{"condition":"close_break"},"invalidation":{"condition":"close_back"},
        "evidence":[{"quantitative_confluence":{"scenario_alignment":"SUPPORTIVE"}}]}]}

def test_opportunity_score_is_descriptive_and_causal():
    out=assess_opportunities(instrument="XAUUSD",scenarios=_scenario_bundle(),as_of="2026-11-30T12:00:00Z",
      evidence={"schema_version":"market-evidence/0.1.0","as_of":"2026-11-30T12:00:00Z","directional_bias":"BULLISH",
        "directional_evidence_score":0.4,"timeframes":[{"status":"AVAILABLE","score":0.7}]},
      thesis={"as_of":"2026-11-30T12:00:00Z","market_directional_bias":"BULLISH"})
    row=out["opportunities"][0]
    assert row["score"]>=0 and row["score"]<=100
    assert row["probability"] is None and row["expected_return"] is None
    assert row["execution_authorized"] is False
    assert out["selection_status"]=="SELECTED_FOR_RISK_REVIEW"

def test_future_source_bundle_rejected():
    import pytest
    with pytest.raises(ValueError):
        assess_opportunities(instrument="XAUUSD",scenarios=_scenario_bundle(),as_of="2026-11-30T12:00:00Z",
          evidence={"schema_version":"market-evidence/0.1.0","as_of":"2026-11-30T13:00:00Z"})

def test_incomplete_candidate_fails_closed():
    b=_scenario_bundle();b["candidates"][0]["trigger"]=None
    out=assess_opportunities(instrument="XAUUSD",scenarios=b,as_of=b["as_of"])
    row=out["opportunities"][0]
    assert "TRIGGER_MISSING" in row["blockers"]
    assert out["selection_status"]=="NO_SELECTABLE_OPPORTUNITY"

def test_no_candidates_is_valid():
    b=_scenario_bundle();b["candidates"]=[]
    out=assess_opportunities(instrument="XAUUSD",scenarios=b,as_of=b["as_of"])
    assert out["count"]==0 and out["selected_opportunity_id"] is None
