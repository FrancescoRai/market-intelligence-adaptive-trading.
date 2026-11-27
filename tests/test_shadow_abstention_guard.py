from market_intelligence.shadow_abstention_guard import apply_shadow_abstention_guard

def test_guard_abstains_on_low_rank_candidate():
 d={"classification":"TRADE_CANDIDATE","selected_scenario_id":"s1","direction":"BULLISH","risk_review_required":True}
 e={"directional_bias":"BULLISH"};v={"status":"PASS"};f={"status":"PASS"};ev={"status":"PASS"}
 r={"ranked_candidates":[{"scenario_id":"s1","direction":"BULLISH","ranking_score":12}]}
 out=apply_shadow_abstention_guard(d,evidence=e,quality_veto=v,freshness=f,event_risk=ev,scenario_ranking=r)
 assert out["classification"]=="DEFER"
 assert "SCENARIO_RANKING_SCORE_BELOW_ABSTENTION_FLOOR" in out["abstention_guard"]["reason_codes"]
 assert out["execution_authorized"] is False

def test_guard_keeps_existing_no_trade_without_overriding():
 d={"classification":"NO_TRADE","selected_scenario_id":None}
 out=apply_shadow_abstention_guard(d,evidence={"directional_bias":"UNKNOWN"},quality_veto={"status":"PASS"},freshness={"status":"PASS"},event_risk={"status":"PASS"},scenario_ranking={"ranked_candidates":[]})
 assert out["classification"]=="NO_TRADE"
 assert out["abstention_guard"]["abstained"]
