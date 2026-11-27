from market_intelligence.scenario_selection_audit import audit_scenario_selection

def test_selection_audit_retains_selected_and_excluded_and_hashes():
    bundle={"candidates":[{"scenario_id":"s1","timeframe":"H1","direction":"BULLISH","evidence":[{"x":1}]},{"scenario_id":"s2","timeframe":"M15","direction":"BEARISH","evidence":[]}]}
    ranking={"ranked_candidates":[{"scenario_id":"s1","ranking_score":70,"ranking_components":{"a":1}},{"scenario_id":"s2","ranking_score":20,"ranking_components":{"a":0}}]}
    decision={"classification":"TRADE_CANDIDATE","selected_scenario_id":"s1"}
    lifecycle={"s1":{"status":"ACTIVE"},"s2":{"status":"INVALIDATED"}}
    a=audit_scenario_selection(bundle,ranking,decision,lifecycle,as_of="2026-11-27T12:00:00Z")
    assert a["candidate_count"]==2
    assert a["records"][0]["scenario_id"]=="s1"
    assert a["records"][0]["decision_selected"]
    assert a["records"][1]["exclusion_reason_codes"]==["LIFECYCLE_INVALIDATED","DECISION_NOT_SELECTING_CANDIDATE"]
    assert a["audit_hash"]

def test_selection_audit_rejects_naive_cutoff():
    try:audit_scenario_selection({"candidates":[]},{},{"classification":"NO_TRADE"},as_of="2026-11-27T12:00:00")
    except ValueError:pass
    else:raise AssertionError("naive cutoff accepted")


def test_abstention_audit_preserves_original_candidate_and_rejection_reasons():
    bundle={"candidates":[{"scenario_id":"s1","timeframe":"H1","direction":"BULLISH"}]}
    ranking={"ranked_candidates":[{"scenario_id":"s1","ranking_score":70}]}
    decision={"classification":"DEFER","selected_scenario_id":None,"original_selected_scenario_id":"s1","original_direction":"BULLISH","abstention_guard":{"abstained":True,"original_classification":"TRADE_CANDIDATE","original_selected_scenario_id":"s1","reason_codes":["CONTEXT_FRESHNESS_BLOCKED"]}}
    result=audit_scenario_selection(bundle,ranking,decision,{"s1":{"outcome":{"status":"AWAITING_TRIGGER"}}},as_of="2026-11-28T10:00:00Z")
    assert result["selected_scenario_id"]=="s1"
    assert result["decision_classification"]=="TRADE_CANDIDATE"
    assert result["current_disposition"]=="DEFER"
    assert result["records"][0]["decision_selected"] is True
    assert "ABSTENTION_GUARD:CONTEXT_FRESHNESS_BLOCKED" in result["records"][0]["exclusion_reason_codes"]
