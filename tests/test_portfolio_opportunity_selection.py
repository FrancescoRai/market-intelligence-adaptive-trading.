from market_intelligence.portfolio_opportunity_selection import select_portfolio_opportunities

def assessment(symbol,score,oid,as_of="2026-11-30T12:00:00Z"):
    return {"instrument":symbol,"as_of":as_of,"opportunities":[{"instrument":symbol,"opportunity_id":oid,"scenario_id":"S1","direction":"BULLISH","score":score,"classification":"ACCEPTABLE"}]}

def test_selection_caps_correlated_and_same_instrument():
    a=[assessment("XAUUSD",9,"a"),assessment("XAUUSD",8,"b"),assessment("EURUSD",7,"c")]
    result=select_portfolio_opportunities(assessments=a,as_of="2026-11-30T12:00:00Z",correlation_matrix={"XAUUSD":{"EURUSD":0.9}},max_candidates=3)
    assert [x["opportunity_id"] for x in result["selected"]]==["a"]
    assert any(x["reason"]=="INSTRUMENT_CANDIDATE_CAP" for x in result["deferred"])
    assert any(x["reason"]=="CORRELATED_CONCENTRATION_DEFER" for x in result["deferred"])

def test_exposure_limit_fails_closed_when_snapshot_missing():
    a=[assessment("XAUUSD",9,"a")]
    result=select_portfolio_opportunities(assessments=a,as_of="2026-11-30T12:00:00Z",exposure_limits={"XAUUSD":100})
    assert not result["selected"]
    assert result["deferred"][0]["reason"]=="EXPOSURE_UNKNOWN_FAIL_CLOSED"

def test_cutoff_mismatch_is_excluded():
    result=select_portfolio_opportunities(assessments=[assessment("XAUUSD",9,"a","2026-11-29T12:00:00Z")],as_of="2026-11-30T12:00:00Z")
    assert result["candidate_count"]==0
    assert result["deferred"][0]["reason"]=="ASSESSMENT_CUTOFF_MISMATCH_OR_INVALID"
