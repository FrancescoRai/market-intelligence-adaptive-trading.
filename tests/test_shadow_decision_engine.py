from market_intelligence.shadow_decision_engine import assess_market_decision

def test_decision_fail_closed_on_quality_veto():
    c={"instrument":"X","as_of":"2026-01-01T00:00:00Z","bundle_hash":"c"}
    e={"as_of":c["as_of"],"directional_bias":"BULLISH","directional_evidence_score":.4,"evidence_hash":"e","blockers":[]}
    s={"as_of":c["as_of"],"candidates":[]}
    p={"as_of":c["as_of"],"ranked_scenarios":[]}
    q={"status":"BLOCKED","reason_codes":["BAD_DATA"]}
    out=assess_market_decision(context=c,evidence=e,scenarios=s,prioritization=p,quality_veto=q)
    assert out["classification"]=="BLOCKED" and not out["execution_authorized"]

def test_trade_candidate_only_review_not_execution():
    c={"instrument":"X","as_of":"2026-01-01T00:00:00Z","bundle_hash":"c"}
    e={"as_of":c["as_of"],"directional_bias":"BULLISH","directional_evidence_score":.4,"evidence_hash":"e","blockers":[]}
    s={"as_of":c["as_of"]}
    p={"as_of":c["as_of"],"ranked_scenarios":[{"scenario_id":"s","direction":"BULLISH","status":"CONDITIONAL_ONLY","rank_score":50}]}
    q={"status":"PASS"}
    out=assess_market_decision(context=c,evidence=e,scenarios=s,prioritization=p,quality_veto=q)
    assert out["classification"]=="TRADE_CANDIDATE"
    assert out["risk_review_required"] and not out["execution_authorized"]


def test_decision_excludes_invalidated_scenario_from_candidate_selection():
    c={"instrument":"X","as_of":"2026-01-01T00:00:00Z","bundle_hash":"c"}
    e={"as_of":c["as_of"],"directional_bias":"BULLISH","directional_evidence_score":.4,"evidence_hash":"e","blockers":[]}
    s={"as_of":c["as_of"]}
    p={"as_of":c["as_of"],"ranked_scenarios":[{"scenario_id":"s","direction":"BULLISH","status":"CONDITIONAL_ONLY","rank_score":50}]}
    q={"status":"PASS"}
    out=assess_market_decision(context=c,evidence=e,scenarios=s,prioritization=p,quality_veto=q,lifecycle_by_scenario={"s":{"status":"INVALIDATED"}})
    assert out["classification"]=="NO_TRADE"
    assert out["selected_scenario_id"] is None
    assert not out["execution_authorized"]
