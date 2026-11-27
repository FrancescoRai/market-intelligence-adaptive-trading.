from market_intelligence.decision_error_taxonomy import classify_decision_outcome

def test_classifies_directional_mismatch():
    r=classify_decision_outcome({"decision_id":"d1","classification":"TRADE_CANDIDATE","alignment":False})
    assert r["category"]=="DIRECTIONAL_MISMATCH"

def test_unsupported_abstention_not_assumed_correct():
    r=classify_decision_outcome({"decision_id":"d2","classification":"DEFER"})
    assert r["category"]=="UNCLASSIFIED"

def test_data_failure_priority():
    r=classify_decision_outcome({"decision_id":"d3","classification":"TRADE_CANDIDATE","data_quality_failure":True})
    assert r["category"]=="DATA_OR_CONTEXT_FAILURE"
