from market_intelligence.opportunity_decision_bridge import reconcile_opportunity_decision

def test_bridge_reconciles_matching_selected_scenario():
    oa={"as_of":"2026-11-30T12:00:00+00:00","selected_opportunity_id":"O1","opportunities":[{"opportunity_id":"O1","scenario_id":"S1","classification":"HIGH_QUALITY","blockers":[],"conflicts":[]}]}
    d={"classification":"TRADE_CANDIDATE","selected_scenario_id":"S1","decision_id":"D1"}
    x=reconcile_opportunity_decision(opportunity_assessment=oa,decision=d,as_of=oa["as_of"])
    assert x["status"]=="CONSISTENT_FOR_REVIEW"

def test_bridge_defers_scenario_mismatch():
    oa={"as_of":"2026-11-30T12:00:00+00:00","selected_opportunity_id":"O1","opportunities":[{"opportunity_id":"O1","scenario_id":"S2","classification":"HIGH_QUALITY","blockers":[],"conflicts":[]}]}
    d={"classification":"TRADE_CANDIDATE","selected_scenario_id":"S1","decision_id":"D1"}
    x=reconcile_opportunity_decision(opportunity_assessment=oa,decision=d,as_of=oa["as_of"])
    assert x["status"]=="DEFER" and "OPPORTUNITY_SCENARIO_MISMATCH" in x["reasons"]

def test_bridge_not_candidate_is_defer():
    oa={"as_of":"2026-11-30T12:00:00+00:00","selected_opportunity_id":None,"opportunities":[]}
    d={"classification":"NO_TRADE","selected_scenario_id":None,"decision_id":"D1"}
    assert reconcile_opportunity_decision(opportunity_assessment=oa,decision=d,as_of=oa["as_of"])["status"]=="DEFER"
